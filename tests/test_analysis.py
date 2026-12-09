"""Sonuç tablolarının testleri; Aşama Rehberi'ndeki elle yazılmış küçük örnekler."""

import pandas as pd
import pytest

from src.analysis import (
    breakdown_table,
    gold_counts,
    label_distribution,
    majority_baseline,
    paired_all,
    paired_table,
    plot_accuracy,
    results_table,
    write_csv,
)


def record(case_id: str, condition: str, gold: str, parsed: str, lang: str = "tr") -> dict:
    """Elle puanlanmış bir kayıt kurar; valid ve correct parsed'dan çıkarılır."""
    valid = parsed != ""
    return {
        "prompt_id": f"{case_id}-{lang}-{condition}",
        "case_id": case_id,
        "model": "m1",
        "lang": lang,
        "condition": condition,
        "gold": gold,
        "parsed": parsed,
        "valid": valid,
        "correct": valid and parsed == gold,
    }


# Rehber: 4 kayıt – 1 doğru, 2 yanlış, 1 geçersiz.
FOUR = [
    record("T01", "A", "önce", "önce"),
    record("T02", "A", "sonra", "önce"),
    record("T03", "A", "belirlenemez", "sonra"),
    record("T04", "A", "önce", ""),
]

# Rehber: 3 önce, 2 sonra.
CASES = [
    {"id": "T01", "people": ["Ali", "Cem", "Ece"], "clues": [["Ali", "Cem"]], "answer": "önce"},
    {"id": "T02", "people": ["Ali", "Cem"], "clues": [["Ali", "Cem"]], "answer": "önce"},
    {"id": "T03", "people": ["Ali", "Cem", "Ece"], "clues": [["Ali", "Cem"]], "answer": "önce"},
    {"id": "T04", "people": ["Ali", "Cem"], "clues": [["Ali", "Cem"]], "answer": "sonra"},
    {"id": "T05", "people": ["Ali", "Cem"], "clues": [["Ali", "Cem"]], "answer": "sonra"},
]

# 4 vakalık eşlenik örnek: A ve C koşulunda doğru/yanlış durumu elle seçildi.
# T01: ikisinde doğru, T02: yalnız A, T03: yalnız C, T04: ikisi yanlış (C'de geçersiz).
PAIRED = [
    record("T01", "A", "önce", "önce"),
    record("T01", "C", "önce", "önce"),
    record("T02", "A", "sonra", "sonra"),
    record("T02", "C", "sonra", "önce"),
    record("T03", "A", "önce", "sonra"),
    record("T03", "C", "önce", "önce"),
    record("T04", "A", "sonra", "önce"),
    record("T04", "C", "sonra", ""),
]


def test_results_table_four_records() -> None:
    """1 doğru, 2 yanlış, 1 geçersiz: n_total 4, n_correct 1, accuracy 0,25, n_invalid 1."""
    table = results_table(FOUR)
    assert len(table) == 1
    row = table.iloc[0]
    assert (row["n_total"], row["n_correct"], row["n_invalid"]) == (4, 1, 1)
    assert row["accuracy"] == pytest.approx(0.25)
    assert list(table.columns) == [
        "model",
        "lang",
        "condition",
        "n_total",
        "n_correct",
        "accuracy",
        "n_invalid",
    ]


def test_results_table_order() -> None:
    """Satırlar kayıtlardaki ilk görünme sırasıyla dizilir (alfabetik değil)."""
    rows = [
        record("T01", "B", "önce", "önce"),
        record("T01", "A", "önce", "önce"),
        record("T01", "A", "before", "before", lang="en"),
    ]
    table = results_table(rows)
    assert list(zip(table["lang"], table["condition"])) == [("tr", "B"), ("tr", "A"), ("en", "A")]


def test_majority_baseline() -> None:
    """3 önce, 2 sonra: en sık etiketin oranı 0,6."""
    assert majority_baseline(CASES) == pytest.approx(0.6)


def test_label_distribution() -> None:
    """Etiket sayıları verilen sırayla; hiç olmayan etiket 0 olarak görünür."""
    table = label_distribution(CASES, ["önce", "sonra", "belirlenemez"])
    assert table["label"].tolist() == ["önce", "sonra", "belirlenemez"]
    assert table["n_cases"].tolist() == [3, 2, 0]
    assert table["share"].tolist() == pytest.approx([0.6, 0.4, 0.0])


def test_paired_table() -> None:
    """4 vakalık örnekte dört sayı elle beklenenle aynı ve toplamları 4."""
    result = paired_table(PAIRED, "m1", "tr", "A", "C")
    counts = [result[k] for k in ("both_correct", "only_first", "only_second", "both_wrong")]
    assert counts == [1, 1, 1, 1]
    assert sum(counts) == 4
    # Koşulların yeri değişince yalnız ilkinde / yalnız ikincide yer değiştirir.
    swapped = paired_table(PAIRED, "m1", "tr", "C", "A")
    assert (swapped["only_first"], swapped["only_second"]) == (1, 1)


def test_paired_table_missing_case() -> None:
    """Bir vaka iki koşulda birden yoksa eşlenik tablo kurulmaz."""
    with pytest.raises(AssertionError):
        paired_table(PAIRED[:-1], "m1", "tr", "A", "C")


def test_paired_all_pairs() -> None:
    """Üç koşulda A–B, A–C, B–C çiftleri sırayla gelir; her satırın toplamı vaka sayısı."""
    rows = [record(c, cond, "önce", "önce") for c in ("T01", "T02") for cond in "ABC"]
    table = paired_all(rows)
    assert list(zip(table["cond_1"], table["cond_2"])) == [("A", "B"), ("A", "C"), ("B", "C")]
    sums = table[["both_correct", "only_first", "only_second", "both_wrong"]].sum(axis=1)
    assert sums.tolist() == [2, 2, 2]


def test_gold_counts() -> None:
    """Her model, dil ve koşulda gold etiket sayıları."""
    table = gold_counts(FOUR)
    assert dict(zip(table["gold"], table["n"])) == {"önce": 2, "sonra": 1, "belirlenemez": 1}


def test_breakdown_table_by_people() -> None:
    """Kişi sayısına göre doğruluk: 3 kişilik T01 doğru, T03 yanlış; 2 kişilik ikisi yanlış."""
    table = breakdown_table(FOUR, CASES, "n_people")
    got = {row.n_people: (row.n_total, row.n_correct) for row in table.itertuples()}
    assert got == {3: (2, 1), 2: (2, 0)}


def test_breakdown_table_order() -> None:
    """Grup içinde by değerleri verilen sırayla; verilmezse küçükten büyüğe dizilir."""
    by_answer = breakdown_table(FOUR, CASES, "answer", order=["sonra", "önce"])
    assert by_answer["answer"].tolist() == ["sonra", "önce"]
    assert by_answer["n_total"].tolist() == [1, 3]
    assert breakdown_table(FOUR, CASES, "n_people")["n_people"].tolist() == [2, 3]
    with pytest.raises(AssertionError):
        breakdown_table(FOUR, CASES, "answer", order=["önce"])


def test_write_csv_bom_and_lf(tmp_path) -> None:
    """CSV UTF-8 BOM ile başlar, satır sonu LF ve Türkçe karakterler olduğu gibi yazılır."""
    path = tmp_path / "t.csv"
    write_csv(pd.DataFrame({"label": ["önce", "belirlenemez"]}), path)
    raw = path.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" not in raw
    assert raw.decode("utf-8-sig") == "label\nönce\nbelirlenemez\n"


def test_plot_accuracy_writes_png(tmp_path) -> None:
    """Grafik dosyası yazılır ve PNG imzasıyla başlar."""
    rows = [
        record(c, cond, "önce", "önce", lang=lang)
        for c in ("T01", "T02")
        for lang in ("tr", "en")
        for cond in "ABC"
    ]
    path = tmp_path / "fig.png"
    plot_accuracy(results_table(rows), 0.34, path)
    assert path.read_bytes().startswith(b"\x89PNG")
