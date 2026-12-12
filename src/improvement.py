"""İyileştirme çalışması (Aşama 11): yeni talimatlı metinler, son satırı puanlama, karşılaştırma.

Ana deneyin metinleri yalnızca talimat değiştirilerek yeniden kullanılır: ipucu cümleleri, soru
cümlesi ve cevap satırı ("Cevap:"/"Answer:") aynen kalır; soru satırındaki talimat ve sistem
mesajı config.yaml → improvement'tan gelir. Model önce sırayı, son satıra cevabı yazar; puanlama
yalnızca son boş olmayan satıra, ana deneyle aynı kuralla (src/scoring.py → score) uygulanır.
"""

import re

import pandas as pd

from src.analysis import GROUP_KEYS
from src.config import load_config
from src.errors import answer_label_table
from src.scoring import normalize, score, strip_answer_cue

# Soru cümlesi soru satırının ilk "?" işaretinde biter; ardından gelen talimat değiştirilir.
QUESTION_END = "?"
LABEL_COLUMNS = ["once", "sonra", "belirlenemez", "gecersiz"]

# Geçersiz cevapların alt türleri; kurallar invalid_subtype'ta, bu sırayla denenir.
INVALID_SUBTYPES = ["kesilmis", "tekrar", "cumle", "diger"]
# kesilmis: token sayısı yerelde ölçülemez (Qwen ve Kumru tokenizer'ı yalnızca Colab'da,
# src/run_models.py'de yüklenir). Yaklaşık kural: cevap en az TRUNCATED_MIN_CHARS karakter ve
# cümle sonu işaretiyle (SENTENCE_END) bitmiyor, yani yarıda kesilmiş. 150 token İngilizcede
# yaklaşık 450–650 karakter; bu çalıştırmada kesilmiş görünen en kısa cevap 461 karakter.
TRUNCATED_MIN_CHARS = 400
SENTENCE_END = (".", "!", "?")
# cumle: son satırda (cevap satırı ve noktalama atıldıktan sonra) en az bu kadar kelime var.
SENTENCE_MIN_WORDS = 3
# İpucu cümleleri metinde " " ile ayrılır ve her biri noktayla biter.
CLUE_SPLIT = re.compile(r"(?<=\.)\s+")


def split_question_line(line: str) -> tuple[str, str]:
    """Soru satırını (soru cümlesi, talimat) olarak ikiye ayırır; soru cümlesi "?" ile biter."""
    end = line.index(QUESTION_END) + len(QUESTION_END)
    return line[:end], line[end:].strip()


def make_improve_prompts(prompts: list[dict], cfg: dict) -> list[dict]:
    """Ana deneyin metinlerinden yeni talimatlı metinleri üretir; öteki alanlar aynen kalır."""
    imp = cfg["improvement"]
    sep = cfg["prompts"]["user_sep"]
    out = []
    for prompt in prompts:
        lang = prompt["lang"]
        # Kullanıcı mesajı = ipuçları + soru satırı + cevap satırı (config.yaml → prompts).
        clues, question_line, cue = prompt["user"].split(sep)
        assert cue == cfg["prompts"]["answer_cue"][lang], f"{prompt['prompt_id']}: cevap satırı"
        question, old_instruction = split_question_line(question_line)
        # Değiştirilen kısım gerçekten ana deneyin talimatı olmalı (şablondaki "?"den sonrası).
        _, template_instruction = split_question_line(cfg["prompts"]["question"][lang])
        assert old_instruction == template_instruction, f"{prompt['prompt_id']}: talimat"
        new_question_line = f"{question} {imp['instruction'][lang]}"
        out.append(
            {
                **prompt,
                "prompt_id": prompt["prompt_id"] + imp["id_suffix"],
                "system": imp["system"][lang],
                "user": sep.join([clues, new_question_line, cue]),
            }
        )
    return out


def last_line(text: str) -> str:
    """Metnin son boş olmayan satırını (baş ve sondaki boşluklar atılmış) döndürür."""
    lines = [line.strip() for line in (text or "").splitlines()]
    nonempty = [line for line in lines if line]
    return nonempty[-1] if nonempty else ""


def score_improve(responses: list[dict], cfg: dict) -> list[dict]:
    """Her cevabın son satırını ana deneyin kuralıyla puanlar; kaydın kopyasına alanlar ekler.

    Eklenen alanlar: last_line, parsed, valid, correct. Ham cevaba dokunulmaz.
    """
    scored = []
    for record in responses:
        line = last_line(record["raw_response"])
        parsed, valid = score(line, record["lang"], cfg)
        correct = valid and parsed == record["gold"]
        scored.append(
            {**record, "last_line": line, "parsed": parsed, "valid": valid, "correct": correct}
        )
    return scored


def base_prompt_id(prompt_id: str, suffix: str) -> str:
    """Yeni metnin kimliğinden ana deneydeki kimliği çıkarır (V001-tr-A-imp -> V001-tr-A)."""
    return prompt_id.removesuffix(suffix)


def compare(
    old_scored: list[dict], new_scored: list[dict], suffix: str | None = None
) -> pd.DataFrame:
    """Model × dil × koşul için eski ve yeni doğruları ve eşleşik dört sayıyı döndürür.

    Sütunlar: n, old_correct, new_correct, diff (yeni − eski), both_correct, only_old,
    only_new, both_wrong. Her yeni cevap aynı model ve aynı metindeki eski cevapla eşleşir.
    suffix verilmezse config.yaml → improvement.id_suffix kullanılır.
    """
    if suffix is None:
        suffix = load_config()["improvement"]["id_suffix"]
    old = {(r["model"], r["prompt_id"]): r for r in old_scored}
    new = {(r["model"], base_prompt_id(r["prompt_id"], suffix)): r for r in new_scored}
    # Eşleşik karşılaştırma: iki tarafta da aynı (model, metin) kümesi olmalı.
    assert old.keys() == new.keys(), "Eski ve yeni cevaplarda (model, metin) kümesi farklı"
    rows = []
    for key, n in new.items():
        o = old[key]
        assert o["gold"] == n["gold"], f"{key}: doğru etiket farklı"
        a, b = bool(o["correct"]), bool(n["correct"])
        rows.append({k: n[k] for k in GROUP_KEYS} | {"old": a, "new": b})
    df = pd.DataFrame(rows)
    df["both_correct"] = df["old"] & df["new"]
    df["only_old"] = df["old"] & ~df["new"]
    df["only_new"] = ~df["old"] & df["new"]
    df["both_wrong"] = ~df["old"] & ~df["new"]
    table = (
        df.groupby(GROUP_KEYS, sort=False)
        .agg(
            n=("old", "size"),
            old_correct=("old", "sum"),
            new_correct=("new", "sum"),
            both_correct=("both_correct", "sum"),
            only_old=("only_old", "sum"),
            only_new=("only_new", "sum"),
            both_wrong=("both_wrong", "sum"),
        )
        .reset_index()
    )
    table["diff"] = table["new_correct"] - table["old_correct"]
    columns = [*GROUP_KEYS, "n", "old_correct", "new_correct", "diff"]
    return table[columns + ["both_correct", "only_old", "only_new", "both_wrong"]]


def label_distribution(scored: list[dict], cfg: dict) -> pd.DataFrame:
    """Model × dil × koşul için yazılan etiketleri sayar: once, sonra, belirlenemez, gecersiz.

    src/errors.py → answer_label_table'ı kullanır (etiketler dilden bağımsız sütunlarda).
    """
    table = answer_label_table(scored, cfg)
    return table[[*GROUP_KEYS, *LABEL_COLUMNS]]


def valid_accuracy_table(scored: list[dict], cfg: dict) -> pd.DataFrame:
    """Yazılan etiketler ve yalnızca geçerli cevaplarda doğruluk (doğru / geçerli).

    Sütunlar: once, sonra, belirlenemez, gecersiz, n_valid, n_correct, valid_accuracy.
    Geçerli cevabı olmayan grupta valid_accuracy boştur (NaN).
    """
    table = label_distribution(scored, cfg)
    df = pd.DataFrame(scored)
    counts = (
        df.groupby(GROUP_KEYS, sort=False)
        .agg(n_valid=("valid", "sum"), n_correct=("correct", "sum"))
        .reset_index()
    )
    table = table.merge(counts, on=GROUP_KEYS, how="left", validate="one_to_one")
    valid = table["n_valid"].where(table["n_valid"] > 0)
    table["valid_accuracy"] = (table["n_correct"] / valid).round(3)
    return table


def repeated_fragments(user: str, lang: str, cfg: dict) -> list[str]:
    """Metinden, cevapta tekrar edilirse "tekrar" sayılan parçaları normalleştirilmiş döndürür.

    Parçalar: her ipucu cümlesi, soru cümlesi ("Soru:"/"Question:" olmadan) ve talimattaki
    etiket listesi (son ":"dan sonrası, ör. "önce, sonra ya da belirlenemez").
    """
    clues, question_line, _ = user.split(cfg["prompts"]["user_sep"])
    question, instruction = split_question_line(question_line)
    question = question.split(":", 1)[-1]
    fragments = [*CLUE_SPLIT.split(clues), question, instruction.rsplit(":", 1)[-1]]
    return [normalize(f, lang) for f in fragments if normalize(f, lang)]


def invalid_subtype(record: dict, cfg: dict) -> str:
    """Geçersiz bir cevabın alt türünü döndürür; geçerli cevapta boş metin.

    Kurallar sırayla denenir, ilk tutan alt türü verir:
    1. kesilmis: ham cevap en az TRUNCATED_MIN_CHARS karakter ve sonu SENTENCE_END ile bitmiyor.
    2. tekrar: son satırda bir ipucu cümlesi, soru cümlesi ya da talimattaki etiket listesi geçiyor.
    3. cumle: son satır en az SENTENCE_MIN_WORDS kelime (etiket yerine cümle).
    4. diger: geri kalan her şey (ör. tek isim, iki etiket yan yana).
    """
    if record["valid"]:
        return ""
    lang = record["lang"]
    raw = record["raw_response"].rstrip()
    if len(raw) >= TRUNCATED_MIN_CHARS and not raw.endswith(SENTENCE_END):
        return "kesilmis"
    body = strip_answer_cue(normalize(last_line(raw), lang), lang, cfg)
    padded = f" {body} "
    if any(f" {frag} " in padded for frag in repeated_fragments(record["user"], lang, cfg)):
        return "tekrar"
    if len(body.split()) >= SENTENCE_MIN_WORDS:
        return "cumle"
    return "diger"


def invalid_table(scored: list[dict], cfg: dict) -> pd.DataFrame:
    """Model × dil × koşul için geçersiz cevapların alt türlerini sayar (geçersizi olan gruplar)."""
    rows = [
        {**{k: r[k] for k in GROUP_KEYS}, "alt_tur": invalid_subtype(r, cfg)}
        for r in scored
        if not r["valid"]
    ]
    df = pd.DataFrame(rows, columns=[*GROUP_KEYS, "alt_tur"])
    table = (
        df.groupby([*GROUP_KEYS, "alt_tur"], sort=False)
        .size()
        .unstack("alt_tur", fill_value=0)
        .reindex(columns=INVALID_SUBTYPES, fill_value=0)
    )
    table.columns.name = None
    table["toplam"] = table.sum(axis=1)
    return table.reset_index()
