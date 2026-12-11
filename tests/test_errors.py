"""Hata analizi fonksiyonlarının testleri; elle yazılmış küçük örnekler, gerçek veri okunmaz."""

import pandas as pd
import pytest

from src.config import load_config
from src.errors import (
    CATEGORIES,
    answer_label_table,
    categorize,
    error_table,
    flip_table,
    SHORT_MAX_WORDS,
    invalid_subtype,
    pick_examples,
    plot_errors,
)

CFG = load_config()

# (gold, parsed, valid) -> kategori; Türkçe ve aynı beş durum İngilizce etiketlerle.
CASES_TR = [
    ("sonra", "önce", True, "ters_cevirme"),
    ("belirlenemez", "sonra", True, "tahmin_yurutme"),
    ("önce", "belirlenemez", True, "asiri_temkin"),
    ("önce", "", False, "gecersiz"),
    ("önce", "önce", True, "dogru"),
]
CASES_EN = [
    ("after", "before", True, "ters_cevirme"),
    ("cannot be determined", "after", True, "tahmin_yurutme"),
    ("before", "cannot be determined", True, "asiri_temkin"),
    ("before", "", False, "gecersiz"),
    ("before", "before", True, "dogru"),
]


@pytest.mark.parametrize("gold, parsed, valid, expected", CASES_TR)
def test_categorize_tr(gold, parsed, valid, expected):
    assert categorize(gold, parsed, valid, "tr", CFG) == expected


@pytest.mark.parametrize("gold, parsed, valid, expected", CASES_EN)
def test_categorize_en(gold, parsed, valid, expected):
    assert categorize(gold, parsed, valid, "en", CFG) == expected


def test_categorize_without_cfg_reads_config():
    assert categorize("sonra", "önce", True, "tr") == "ters_cevirme"


def test_categorize_rejects_unknown_label():
    with pytest.raises(AssertionError):
        categorize("önce", "before", True, "tr", CFG)


@pytest.mark.parametrize(
    "raw, lang, expected",
    [
        ("", "tr", "bos"),
        ("Cevap:", "tr", "bos"),
        ("   ", "en", "bos"),
        ("Did Ali arrive before or after Cem?", "en", "iki_etiket"),
        ("Ali, Cem'den önce mi geldi, sonra mı?", "tr", "iki_etiket"),
        ("after", "tr", "yanlis_dil"),
        ("Cevap: before.", "tr", "yanlis_dil"),
        ("sonra", "en", "yanlis_dil"),
        ("Ali, Cem'den önce geldi.", "tr", "aciklama_uzun"),
        ("After Ali arrived, Cem arrived.", "en", "aciklama_uzun"),
        ("Ali geldi.", "tr", "kisa_etiketsiz"),
    ],
)
def test_invalid_subtype(raw, lang, expected):
    assert invalid_subtype(raw, lang, CFG) == expected


def test_invalid_subtype_short_without_label():
    # Sınır açık: etiketsiz cevap en çok SHORT_MAX_WORDS (3) kelimeyse kısa, fazlası uzun.
    assert SHORT_MAX_WORDS == 3
    assert invalid_subtype("E", "tr", CFG) == "kisa_etiketsiz"
    assert invalid_subtype("Burcu", "tr", CFG) == "kisa_etiketsiz"
    assert invalid_subtype("Cevap: Burcu.", "tr", CFG) == "kisa_etiketsiz"  # cevap satırı sayılmaz
    assert invalid_subtype("Kaan arrived first", "en", CFG) == "kisa_etiketsiz"  # 3 kelime
    assert invalid_subtype("Kaan arrived first today", "en", CFG) == "aciklama_uzun"  # 4 kelime
    # Etiket içeren kısa cevap kisa_etiketsiz değildir.
    assert invalid_subtype("önce geldi", "tr", CFG) == "aciklama_uzun"
    assert invalid_subtype("after", "tr", CFG) == "yanlis_dil"


def record(case_id, condition, gold, parsed, lang="tr", model="m1", raw=None):
    """Elle puanlanmış bir kayıt kurar; valid ve correct parsed'dan çıkarılır."""
    valid = parsed != ""
    return {
        "prompt_id": f"{case_id}-{lang}-{condition}",
        "case_id": case_id,
        "model": model,
        "lang": lang,
        "condition": condition,
        "user": f"metin {case_id}-{condition}",
        "gold": gold,
        "raw_response": parsed if raw is None else raw,
        "parsed": parsed,
        "valid": valid,
        "correct": valid and parsed == gold,
    }


# 2 vaka × 3 koşul: T01 A'da doğru, B'de ters çevirme, C'de geçersiz; T02 üçünde de doğru.
TWO_CASES = [
    record("T01", "A", "önce", "önce"),
    record("T01", "B", "önce", "sonra"),
    record("T01", "C", "önce", "", raw="Ali, Cem'den önce geldi."),
    record("T02", "A", "belirlenemez", "belirlenemez"),
    record("T02", "B", "belirlenemez", "belirlenemez"),
    record("T02", "C", "belirlenemez", "belirlenemez"),
]


def test_flip_table_two_cases():
    table = flip_table(TWO_CASES, CFG)
    assert len(table) == 2
    t01 = table[table["case_id"] == "T01"].iloc[0]
    assert (t01["A"], t01["B"], t01["C"]) == (True, False, False)
    assert t01["desen"] == "DYY" and t01["degisim"] == "degisen"
    assert (t01["kategori_A"], t01["kategori_B"], t01["kategori_C"]) == (
        "dogru",
        "ters_cevirme",
        "gecersiz",
    )
    t02 = table[table["case_id"] == "T02"].iloc[0]
    assert t02["desen"] == "DDD" and t02["degisim"] == "hep_dogru"
    assert list(table.columns[:6]) == ["case_id", "model", "lang", "A", "B", "C"]


def test_flip_table_all_wrong_and_missing_condition():
    rows = [record("T03", c, "sonra", "önce") for c in "ABC"]
    assert flip_table(rows, CFG).iloc[0]["degisim"] == "hep_yanlis"
    with pytest.raises(AssertionError):
        flip_table(TWO_CASES + [record("T04", "A", "önce", "önce")], CFG)


def test_error_table_counts():
    table = error_table(TWO_CASES, CFG)
    assert list(table.columns) == ["model", "lang", "condition", *CATEGORIES, "n_yanlis"]
    by_cond = table.set_index("condition")
    assert by_cond.loc["A", "dogru"] == 2 and by_cond.loc["A", "n_yanlis"] == 0
    assert by_cond.loc["B", "ters_cevirme"] == 1 and by_cond.loc["B", "n_yanlis"] == 1
    assert by_cond.loc["C", "gecersiz"] == 1 and by_cond.loc["C", "dogru"] == 1
    # Her satırda kategorilerin toplamı metin sayısıdır.
    assert (table[CATEGORIES].sum(axis=1) == 2).all()


def test_pick_examples_reproducible_and_short_pool():
    rows = [record(f"T{i:02d}", "A", "önce", "sonra") for i in range(10)]
    first = pick_examples(rows, "ters_cevirme", 3, seed=42, cfg=CFG)
    again = pick_examples(rows, "ters_cevirme", 3, seed=42, cfg=CFG)
    assert len(first) == 3 and first.equals(again)
    assert (first["kategori"] == "ters_cevirme").all()
    # Kategoride n'den az örnek varsa olanların hepsi döner; hiç yoksa boş tablo.
    assert len(pick_examples(TWO_CASES, "gecersiz", 3, seed=42, cfg=CFG)) == 1
    assert pick_examples(TWO_CASES, "asiri_temkin", 3, seed=42, cfg=CFG).empty


def test_answer_label_table_counts_and_reversal_direction():
    rows = [
        # TR, A: 2 ters çevirme (sonra -> önce), 1 doğru önce, 1 geçersiz.
        record("T01", "A", "sonra", "önce"),
        record("T02", "A", "sonra", "önce"),
        record("T03", "A", "önce", "önce"),
        record("T04", "A", "önce", ""),
        # EN, A: iki yönde birer ters çevirme, bir tahmin yürütme, bir aşırı temkin.
        record("T01", "A", "before", "after", lang="en"),
        record("T02", "A", "after", "before", lang="en"),
        record("T03", "A", "cannot be determined", "before", lang="en"),
        record("T04", "A", "before", "cannot be determined", lang="en"),
    ]
    table = answer_label_table(rows, CFG).set_index("lang")
    assert list(table.columns) == [
        "model",
        "condition",
        "once",
        "sonra",
        "belirlenemez",
        "gecersiz",
        "ters_sonra_once",
        "ters_once_sonra",
    ]
    tr, en = table.loc["tr"], table.loc["en"]
    # İngilizce etiketler Türkçeleriyle aynı sütunlara düşer (before = önce ...).
    assert (tr["once"], tr["sonra"], tr["belirlenemez"], tr["gecersiz"]) == (3, 0, 0, 1)
    assert (en["once"], en["sonra"], en["belirlenemez"], en["gecersiz"]) == (2, 1, 1, 0)
    assert (tr["ters_sonra_once"], tr["ters_once_sonra"]) == (2, 0)
    assert (en["ters_sonra_once"], en["ters_once_sonra"]) == (1, 1)
    # Etiket sütunlarının toplamı metin sayısı; iki yönün toplamı ters çevirme sayısı.
    labels = table[["once", "sonra", "belirlenemez", "gecersiz"]].sum(axis=1)
    assert (labels == 4).all()
    reversed_ = error_table(rows, CFG).set_index("lang")["ters_cevirme"]
    assert ((table["ters_sonra_once"] + table["ters_once_sonra"]) == reversed_).all()


def test_plot_errors_writes_png(tmp_path):
    out = tmp_path / "fig.png"
    plot_errors(error_table(TWO_CASES, CFG), out)
    assert out.exists() and out.stat().st_size > 0


def test_error_table_keeps_record_order():
    rows = [
        record("T01", "A", "before", "before", lang="en", model="b"),
        record("T01", "A", "önce", "önce", lang="tr", model="b"),
        record("T01", "A", "önce", "sonra", lang="tr", model="a"),
    ]
    table = error_table(rows, CFG)
    assert isinstance(table, pd.DataFrame)
    assert list(zip(table["model"], table["lang"])) == [("b", "en"), ("b", "tr"), ("a", "tr")]
