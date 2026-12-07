"""Metin şablonlarının (Aşama 4) birebir metin, gold eşlemesi ve hata testleri."""

import pytest

from src.config import load_config
from src.render import gold_label, render_all, render_case, render_clue, render_user

CFG = load_config()

# Zincir vakası: Burcu < Ali < Cem < Deniz; Deniz, Ali'den sonra geldi.
CHAIN = {
    "id": "T01",
    "people": ["Burcu", "Ali", "Cem", "Deniz"],
    "clues": [["Burcu", "Ali"], ["Ali", "Cem"], ["Cem", "Deniz"]],
    "question": ["Deniz", "Ali"],
    "answer": "sonra",
}

# Soru satırı + cevap satırı (Pilot 2 şablonları).
Q_TR = (
    "Soru: Deniz, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. "
    "Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.\n"
    "Cevap:"
)
Q_EN = (
    "Question: Did Deniz arrive before or after Ali? Do not repeat the question. "
    "Write only one of these: before, after, cannot be determined.\n"
    "Answer:"
)
SYS_TR = "Sen mantık sorularını yanıtlayan bir asistansın. Yalnızca istenen kelimeyi yaz."
SYS_EN = "You are an assistant that answers logic questions. Write only the requested word."

# Beklenen metinler elle yazıldı (config'den üretilmedi), böylece şablonlar da sınanır.
EXPECTED_USER = {
    ("tr", "A"): "Burcu, Ali'den önce geldi. Ali, Cem'den önce geldi. Cem, Deniz'den önce geldi.\n"
    + Q_TR,
    ("tr", "B"): "Burcu geldikten sonra Ali geldi. Ali geldikten sonra Cem geldi. "
    "Cem geldikten sonra Deniz geldi.\n" + Q_TR,
    ("tr", "C"): "Ali gelmeden önce Burcu geldi. Cem gelmeden önce Ali geldi. "
    "Deniz gelmeden önce Cem geldi.\n" + Q_TR,
    ("en", "A"): "Burcu arrived before Ali. Ali arrived before Cem. Cem arrived before Deniz.\n"
    + Q_EN,
    ("en", "B"): "After Burcu arrived, Ali arrived. After Ali arrived, Cem arrived. "
    "After Cem arrived, Deniz arrived.\n" + Q_EN,
    ("en", "C"): "Before Ali arrived, Burcu arrived. Before Cem arrived, Ali arrived. "
    "Before Deniz arrived, Cem arrived.\n" + Q_EN,
}


def test_tr_c_exact() -> None:
    """TR-C metni görev tanımındaki metinle karakteri karakterine aynı olmalı."""
    expected = (
        "Ali gelmeden önce Burcu geldi. Cem gelmeden önce Ali geldi. "
        "Deniz gelmeden önce Cem geldi.\n"
        "Soru: Deniz, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. "
        "Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.\n"
        "Cevap:"
    )
    assert render_user(CHAIN, "tr", "C", CFG) == expected


@pytest.mark.parametrize(
    ("lang", "question", "cue"),
    [
        (
            "tr",
            "Soru: Deniz, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. "
            "Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.",
            "Cevap:",
        ),
        (
            "en",
            "Question: Did Deniz arrive before or after Ali? Do not repeat the question. "
            "Write only one of these: before, after, cannot be determined.",
            "Answer:",
        ),
    ],
)
def test_answer_cue_line(lang: str, question: str, cue: str) -> None:
    """Mesaj üç satır olmalı (ipuçları, soru, cevap); son iki satır üç koşulda aynı olmalı."""
    for cond in ["A", "B", "C"]:
        lines = render_user(CHAIN, lang, cond, CFG).split("\n")
        assert len(lines) == 3
        assert lines[1] == question
        assert lines[2] == cue


def test_chain_case_six_records() -> None:
    """Zincir vakasının 6 kaydı beklenen sırada ve beklenen metinlerle birebir aynı olmalı."""
    expected = [
        {
            "prompt_id": f"T01-{lang}-{cond}",
            "case_id": "T01",
            "lang": lang,
            "condition": cond,
            "system": SYS_TR if lang == "tr" else SYS_EN,
            "user": EXPECTED_USER[(lang, cond)],
            "gold": "sonra" if lang == "tr" else "after",
        }
        for lang in ["tr", "en"]
        for cond in ["A", "B", "C"]
    ]
    assert render_case(CHAIN, CFG) == expected


def test_render_clue_examples() -> None:
    """Ayrılma hali ünlü uyumuna göre doğru gelmeli; C'de Y cümlenin başına geçmeli."""
    assert render_clue("Umut", "Kaan", "tr", "A", CFG) == "Umut, Kaan'dan önce geldi."
    assert render_clue("Selin", "Mert", "tr", "C", CFG) == "Mert gelmeden önce Selin geldi."


@pytest.mark.parametrize("lang", ["tr", "en"])
def test_unknown_name_raises(lang: str) -> None:
    """Ayrılma hali sözlükte olmayan bir isim açık bir hata vermeli."""
    with pytest.raises(KeyError, match="Hakan"):
        render_clue("Ali", "Hakan", lang, "A", CFG)
    case = dict(CHAIN, question=["Ali", "Hakan"])
    with pytest.raises(KeyError, match="Hakan"):
        render_user(case, lang, "B", CFG)


def test_gold_mapping_en() -> None:
    """TR etiketler labels listelerinin sırasına göre İngilizceye eşlenmeli."""
    assert gold_label("önce", "en", CFG) == "before"
    assert gold_label("sonra", "en", CFG) == "after"
    assert gold_label("belirlenemez", "en", CFG) == "cannot be determined"
    for label in CFG["labels"]["tr"]:
        assert gold_label(label, "tr", CFG) == label


def test_render_all_order() -> None:
    """render_all sırası vaka, dil (tr, en), koşul (A, B, C) olmalı."""
    other = dict(CHAIN, id="T02", answer="önce", question=["Ali", "Deniz"])
    ids = [r["prompt_id"] for r in render_all([CHAIN, other], CFG)]
    assert ids == [
        f"{cid}-{lang}-{cond}" for cid in ["T01", "T02"] for lang in ["tr", "en"] for cond in "ABC"
    ]
