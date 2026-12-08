"""Modelleri Colab'da yükleyip istem metinlerine cevap üreten ve ham cevapları yazan fonksiyonlar.

torch ve transformers projede yalnızca bu dosyada içe aktarılır (Kural A-9); bu dosya yalnızca
Colab'da (GPU ile) çalışır, yerel bilgisayarda içe aktarılmaz.
"""

import gc
import platform
from importlib.metadata import PackageNotFoundError, version
import time
from datetime import datetime, timezone
from pathlib import Path

import accelerate
import huggingface_hub
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from src.io_utils import read_jsonl, write_jsonl


def get_revision(model_name: str) -> str:
    """Modelin Hugging Face'teki güncel revision kodunu (40 karakterlik commit kodu) döndürür."""
    return huggingface_hub.HfApi().model_info(model_name).sha


def load_model(
    model_name: str, revision: str, dtype: str, quantization: dict | None = None
) -> tuple:
    """Tokenizer ve modeli verilen revision ile GPU'ya yükler; (tokenizer, model) döndürür."""
    tokenizer = AutoTokenizer.from_pretrained(model_name, revision=revision)
    extra = {}
    if quantization:
        # 4-bit yükleme (bitsandbytes); hesaplama yine config'deki dtype (float16) ile yapılır.
        extra["quantization_config"] = BitsAndBytesConfig(
            **quantization, bnb_4bit_compute_dtype=getattr(torch, dtype)
        )
    model = AutoModelForCausalLM.from_pretrained(
        model_name, revision=revision, dtype=getattr(torch, dtype), device_map="auto", **extra
    )
    model.eval()
    return tokenizer, model


def load_from_config(model_cfg: dict, gen_cfg: dict) -> tuple:
    """config.yaml'daki model ve üretim ayarlarıyla load_model'i çağırır."""
    # Modelin kendi dtype ayarı varsa (Pilot 3: Kumru float32) generation.dtype'ın yerine geçer.
    dtype = model_cfg.get("dtype", gen_cfg["dtype"])
    return load_model(
        model_cfg["name"], model_cfg["revision"], dtype, model_cfg.get("quantization")
    )


def free_gpu_memory() -> None:
    """Silinen modelin GPU belleğini boşaltır; iki model aynı anda bellekte tutulmaz."""
    # Çağıran fonksiyon önce kendi model değişkenini siler (del model); burada bellek toplanır.
    gc.collect()
    torch.cuda.empty_cache()


def stop_token_ids(tok, model, stop_tokens: list[str]) -> list[int]:
    """Modelin bitiş token'larına config'deki stop_tokens'ı ekler; kimlik listesi döndürür."""
    eos = model.generation_config.eos_token_id
    ids = [] if eos is None else [eos] if isinstance(eos, int) else list(eos)
    for token in stop_tokens:
        token_id = tok.convert_tokens_to_ids(token)
        assert token_id != tok.unk_token_id, f"{token} tokenizer'da yok"
        ids.append(token_id)
    return ids


def generate_one(
    tok, model, system: str, user: str, gen_cfg: dict, stop_tokens: list[str] | None = None
) -> tuple[str, float]:
    """Sohbet şablonuyla tek cevap üretir; yalnızca yeni token'ları çözer, süreyi saniye verir."""
    # stop_tokens yalnızca config'de verilen modelde (Turkcell) kullanılır; ötekiler değişmez.
    extra = {"eos_token_id": stop_token_ids(tok, model, stop_tokens)} if stop_tokens else {}
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
    input_len = inputs["input_ids"].shape[1]

    start = time.perf_counter()
    with torch.inference_mode():
        out = model.generate(
            **inputs,
            max_new_tokens=gen_cfg["max_new_tokens"],
            do_sample=gen_cfg["do_sample"],
            repetition_penalty=gen_cfg["repetition_penalty"],
            # Modelin kendi generation_config'indeki örnekleme ayarları (Qwen: temperature 0.7,
            # top_p 0.8, top_k 20) greedy'de kullanılmaz; açıkça boşaltılır.
            temperature=None,
            top_p=None,
            top_k=None,
            **extra,
        )
    seconds = time.perf_counter() - start

    # Yalnızca üretilen kısım: out[0][input_len:]; yoksa promptun kendisi cevaba karışır.
    new_tokens = out[0][input_len:]
    # Ham cevap hiç temizlenmez (boşluk dahil); temizlik puanlamanın işi.
    response = tok.decode(new_tokens, skip_special_tokens=True, clean_up_tokenization_spaces=False)
    return response, seconds


def run_model(prompts: list[dict], model_key: str, cfg: dict, out_path: str | Path) -> list[dict]:
    """Bütün metinleri bir modelde çalıştırır, her kayda model bilgisi ve cevabı ekleyip yazar."""
    model_cfg = cfg["models"][model_key]
    gen_cfg = cfg["generation"]
    out_path = Path(out_path)

    # Oturum yarıda kaldıysa dosyadaki cevaplar korunur, kalan metinlerden devam edilir.
    results = read_jsonl(out_path) if out_path.exists() else []
    expected = (model_cfg["name"], model_cfg["revision"])
    for row in results:
        found = (row["model_name"], row["revision"])
        assert found == expected, f"{out_path.name} başka bir model ya da revision ile yazılmış"
    done = {row["prompt_id"] for row in results}

    tok, model = load_from_config(model_cfg, gen_cfg)
    for prompt in prompts:
        if prompt["prompt_id"] in done:
            continue
        raw_response, seconds = generate_one(
            tok, model, prompt["system"], prompt["user"], gen_cfg, model_cfg.get("stop_tokens")
        )
        results.append(
            {
                **prompt,
                "model": model_key,
                "model_name": model_cfg["name"],
                "revision": model_cfg["revision"],
                "raw_response": raw_response,
                "seconds": round(seconds, 3),
                "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
        )
        if len(results) % gen_cfg["checkpoint_every"] == 0:
            write_jsonl(out_path, results)  # ara kayıt: oturum kopsa da iş kaybolmaz

    # Kayıtlar metin dosyasındaki sırayla yazılır.
    order = {prompt["prompt_id"]: i for i, prompt in enumerate(prompts)}
    results.sort(key=lambda row: order[row["prompt_id"]])
    write_jsonl(out_path, results)
    del tok, model
    free_gpu_memory()
    return results


def check_determinism(rows: list[dict], model_key: str, cfg: dict) -> list[str]:
    """Cevaplanmış metinleri yeniden çalıştırır; cevabı değişen prompt_id'leri döndürür."""
    model_cfg = cfg["models"][model_key]
    gen_cfg = cfg["generation"]
    tok, model = load_from_config(model_cfg, gen_cfg)
    changed = []
    for row in rows:
        again, _ = generate_one(
            tok, model, row["system"], row["user"], gen_cfg, model_cfg.get("stop_tokens")
        )
        if again != row["raw_response"]:
            changed.append(row["prompt_id"])
    del tok, model
    free_gpu_memory()
    return changed


def gpu_name() -> str:
    """Kullanılan GPU'nun adını döndürür; GPU yoksa boş metin."""
    return torch.cuda.get_device_name(0) if torch.cuda.is_available() else ""


def library_versions() -> dict[str, str]:
    """Python ve model kütüphanelerinin sürümlerini döndürür (requirements-colab.txt için)."""
    return {
        "python": platform.python_version(),
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "accelerate": accelerate.__version__,
        "huggingface_hub": huggingface_hub.__version__,
        "bitsandbytes": package_version("bitsandbytes"),
    }


def package_version(name: str) -> str:
    """Kurulu paketin sürümünü döndürür; kurulu değilse "kurulu değil" yazar."""
    try:
        return version(name)
    except PackageNotFoundError:
        return "kurulu değil"
