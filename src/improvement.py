"""İyileştirme çalışması (Aşama 11): yeni talimatlı metinler, son satırı puanlama, karşılaştırma.

Ana deneyin metinleri yalnızca talimat değiştirilerek yeniden kullanılır: ipucu cümleleri, soru
cümlesi ve cevap satırı ("Cevap:"/"Answer:") aynen kalır; soru satırındaki talimat ve sistem
mesajı config.yaml → improvement'tan gelir. Model önce sırayı, son satıra cevabı yazar; puanlama
yalnızca son boş olmayan satıra, ana deneyle aynı kuralla (src/scoring.py → score) uygulanır.
"""

import pandas as pd

from src.analysis import GROUP_KEYS
from src.config import load_config
from src.errors import answer_label_table
from src.scoring import score

# Soru cümlesi soru satırının ilk "?" işaretinde biter; ardından gelen talimat değiştirilir.
QUESTION_END = "?"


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
    return table[[*GROUP_KEYS, "once", "sonra", "belirlenemez", "gecersiz"]]
