"""İyileştirme fonksiyonlarının testleri; elle yazılmış küçük örnekler, gerçek veri okunmaz."""

import math

import pytest

from src.config import load_config
from src.improvement import (
    INVALID_SUBTYPES,
    TRUNCATED_MIN_CHARS,
    compare,
    invalid_subtype,
    invalid_table,
    label_distribution,
    last_line,
    make_improve_prompts,
    score_improve,
    valid_accuracy_table,
)

CFG = load_config()
IMP = CFG["improvement"]

# Ana deneydeki biçimde iki metin (full_prompts.jsonl'deki gibi), elle yazılmış.
OLD_PROMPTS = [
    {
        "prompt_id": "V001-tr-B",
        "case_id": "V001",
        "lang": "tr",
        "condition": "B",
        "system": CFG["prompts"]["system"]["tr"],
        "user": "Ali geldikten sonra Zeynep geldi. Deniz geldikten sonra Zeynep geldi.\n"
        "Soru: Ali, Deniz'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu "
        "kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.\nCevap:",
        "gold": "belirlenemez",
    },
    {
        "prompt_id": "V001-en-C",
        "case_id": "V001",
        "lang": "en",
        "condition": "C",
        "system": CFG["prompts"]["system"]["en"],
        "user": "Before Zeynep arrived, Ali arrived. Before Zeynep arrived, Deniz arrived.\n"
        "Question: Did Ali arrive before or after Deniz? Do not repeat the question. Write only "
        "one of these: before, after, cannot be determined.\nAnswer:",
        "gold": "cannot be determined",
    },
]
QUESTIONS = {
    "tr": "Soru: Ali, Deniz'den önce mi geldi, sonra mı?",
    "en": "Question: Did Ali arrive before or after Deniz?",
}


def test_last_line():
    assert last_line("Burcu, Ali, Cem\n\nsonra\n") == "sonra"


def test_last_line_edge_cases():
    assert last_line("") == ""
    assert last_line("  \n\n") == ""
    assert last_line("önce") == "önce"
    assert last_line("Sıra: Ali, Cem\r\n  Cevap: sonra  \r\n") == "Cevap: sonra"


@pytest.mark.parametrize("index", [0, 1])
def test_make_improve_prompts_changes_only_instruction(index):
    old = OLD_PROMPTS[index]
    lang = old["lang"]
    new = make_improve_prompts([old], CFG)[0]
    old_clues, old_question, old_cue = old["user"].split("\n")
    new_clues, new_question, new_cue = new["user"].split("\n")
    # İpucu cümleleri, soru cümlesi ve cevap satırı aynı; yalnızca talimat değişti.
    assert new_clues == old_clues
    assert new_cue == old_cue == CFG["prompts"]["answer_cue"][lang]
    assert old_question.startswith(QUESTIONS[lang] + " ")
    assert new_question == f"{QUESTIONS[lang]} {IMP['instruction'][lang]}"
    # Sistem mesajı ve kimlik değişti; öteki alanlar aynen korundu.
    assert new["system"] == IMP["system"][lang]
    assert new["prompt_id"] == old["prompt_id"] + IMP["id_suffix"]
    for key in ("case_id", "lang", "condition", "gold"):
        assert new[key] == old[key]
    assert set(new) == set(old)
    # Girdi değişmedi.
    assert old["prompt_id"] == OLD_PROMPTS[index]["prompt_id"] and "-imp" not in old["prompt_id"]


def test_make_improve_prompts_rejects_unknown_instruction():
    bad = {**OLD_PROMPTS[0], "user": OLD_PROMPTS[0]["user"].replace("Soruyu tekrar", "Tekrar")}
    with pytest.raises(AssertionError):
        make_improve_prompts([bad], CFG)


def test_score_improve_uses_last_line():
    responses = [
        {"lang": "tr", "gold": "sonra", "raw_response": "Sıra: Burcu, Ali, Cem\n\nCevap: sonra\n"},
        {"lang": "tr", "gold": "önce", "raw_response": "önce\nAli, Cem'den sonra geldi."},
        {
            "lang": "en",
            "gold": "cannot be determined",
            "raw_response": "Ali, ?\nCannot be determined.",
        },
    ]
    scored = score_improve(responses, CFG)
    assert [r["last_line"] for r in scored] == [
        "Cevap: sonra",
        "Ali, Cem'den sonra geldi.",
        "Cannot be determined.",
    ]
    assert [(r["parsed"], r["valid"], r["correct"]) for r in scored] == [
        ("sonra", True, True),
        ("", False, False),
        ("cannot be determined", True, True),
    ]
    assert responses[0].keys() == {"lang", "gold", "raw_response"}  # girdi değişmedi


def record(model, prompt_id, correct, lang="tr", condition="A", gold="önce", parsed=None):
    """Elle yazılmış puanlanmış kayıt."""
    parsed = gold if parsed is None else parsed
    return {
        "model": model,
        "prompt_id": prompt_id,
        "lang": lang,
        "condition": condition,
        "gold": gold,
        "parsed": parsed,
        "valid": parsed != "",
        "correct": correct,
    }


def test_compare_paired_counts():
    # m1-tr-A: 4 metin, dört durumun her biri bir kez; m1-tr-B: 2 metin, ikisi de yalnız yenide.
    pattern_a = [(True, True), (True, False), (False, True), (False, False)]
    pattern_b = [(False, True), (False, True)]
    old, new = [], []
    for i, (o, n) in enumerate(pattern_a):
        old.append(record("m1", f"V00{i}-tr-A", o))
        new.append(record("m1", f"V00{i}-tr-A-imp", n))
    for i, (o, n) in enumerate(pattern_b):
        old.append(record("m1", f"V00{i}-tr-B", o, condition="B"))
        new.append(record("m1", f"V00{i}-tr-B-imp", n, condition="B"))
    table = compare(old, list(reversed(new)), suffix="-imp").set_index("condition")
    a, b = table.loc["A"], table.loc["B"]
    assert (a["n"], a["old_correct"], a["new_correct"], a["diff"]) == (4, 2, 2, 0)
    assert (a["both_correct"], a["only_old"], a["only_new"], a["both_wrong"]) == (1, 1, 1, 1)
    assert (b["n"], b["old_correct"], b["new_correct"], b["diff"]) == (2, 0, 2, 2)
    assert (b["both_correct"], b["only_old"], b["only_new"], b["both_wrong"]) == (0, 0, 2, 0)
    assert list(table.columns[:2]) == ["model", "lang"]


def test_compare_requires_same_texts():
    old = [record("m1", "V001-tr-A", True), record("m1", "V002-tr-A", True)]
    new = [record("m1", "V001-tr-A-imp", True)]
    with pytest.raises(AssertionError):
        compare(old, new, suffix="-imp")


def test_label_distribution():
    scored = [
        record("m1", "V001-tr-A-imp", True, gold="önce"),
        record("m1", "V002-tr-A-imp", False, gold="sonra", parsed="önce"),
        record("m1", "V003-tr-A-imp", False, gold="sonra", parsed=""),
        record("m1", "V001-en-A-imp", True, lang="en", gold="cannot be determined"),
    ]
    table = label_distribution(scored, CFG).set_index("lang")
    assert list(table.columns) == [
        "model",
        "condition",
        "once",
        "sonra",
        "belirlenemez",
        "gecersiz",
    ]
    assert tuple(table.loc["tr", ["once", "sonra", "belirlenemez", "gecersiz"]]) == (2, 0, 0, 1)
    assert tuple(table.loc["en", ["once", "sonra", "belirlenemez", "gecersiz"]]) == (0, 0, 1, 0)


def test_valid_accuracy_table():
    scored = [
        record("m1", "V001-tr-A-imp", True, gold="önce"),
        record("m1", "V002-tr-A-imp", False, gold="sonra", parsed="önce"),
        record("m1", "V003-tr-A-imp", False, gold="sonra", parsed=""),
        record("m1", "V001-en-A-imp", False, lang="en", gold="after", parsed=""),
    ]
    table = valid_accuracy_table(scored, CFG).set_index("lang")
    # TR: 3 cevaptan 2'si geçerli, 1'i doğru -> 0,5. EN: geçerli cevap yok -> boş (NaN).
    assert (table.loc["tr", "n_valid"], table.loc["tr", "n_correct"]) == (2, 1)
    assert table.loc["tr", "valid_accuracy"] == 0.5
    assert table.loc["en", "n_valid"] == 0 and math.isnan(table.loc["en", "valid_accuracy"])
    assert table.loc["tr", "gecersiz"] == 1


# Alt tür testleri için metinler: OLD_PROMPTS'tan üretilen yeni talimatlı metinler.
NEW_PROMPTS = {p["lang"]: p for p in make_improve_prompts(OLD_PROMPTS, CFG)}


def invalid(lang, raw):
    """Elle yazılmış ham cevabı puanlar; tek kaydı döndürür."""
    prompt = NEW_PROMPTS[lang]
    return score_improve([{**prompt, "model": "m1", "raw_response": raw}], CFG)[0]


@pytest.mark.parametrize(
    "lang, raw, expected",
    [
        # Geçerli cevap: alt tür yok.
        ("tr", "Ali, Deniz, Zeynep\n\nCevap: belirlenemez", ""),
        # kesilmis: uzun ve cümle sonu işareti olmadan bitiyor (son satırda "before" geçse de).
        ("en", "x " * (TRUNCATED_MIN_CHARS // 2) + "\n- Ali arrived before", "kesilmis"),
        # Uzun ama noktayla bitiyor: kesilmis değil, son satır cümle.
        ("en", "x " * (TRUNCATED_MIN_CHARS // 2) + "\nAli arrived before Deniz.", "cumle"),
        # Kısa ve yarıda: kesilmis değil (uzunluk sınırının altında).
        ("en", "Ali, Deniz\nAli arrived", "diger"),
        # tekrar: ipucu cümlesi, soru cümlesi, talimattaki etiket listesi.
        ("en", "Before Zeynep arrived, Ali arrived.", "tekrar"),
        ("tr", "Sıra:\nAli geldikten sonra Zeynep geldi.", "tekrar"),
        ("en", "Answer: Did Ali arrive before or after Deniz?", "tekrar"),
        ("tr", "Ali, Deniz'den önce mi geldi, sonra mı?", "tekrar"),
        ("tr", "önce, sonra ya da belirlenemez", "tekrar"),
        ("en", "The answer is: before, after, or cannot be determined.", "tekrar"),
        # cumle: son satır en az 3 kelime.
        ("en", "The answer is: before.", "cumle"),
        ("tr", "Sıra: Ali, Deniz\nAli, Deniz'den önce geldi. Cevap: önce", "cumle"),
        # diger: kısa, etiket değil.
        ("tr", "Selin", "diger"),
        ("tr", "Ali, Deniz\n\nÖnce, sonra", "diger"),
    ],
)
def test_invalid_subtype(lang, raw, expected):
    assert invalid_subtype(invalid(lang, raw), CFG) == expected


def test_invalid_table():
    scored = [
        invalid("en", "The answer is: before."),
        invalid("en", "Selin"),
        invalid("en", "Answer: cannot be determined"),
        invalid("tr", "önce, sonra ya da belirlenemez"),
    ]
    table = invalid_table(scored, CFG).set_index("lang")
    assert list(table.columns) == ["model", "condition", *INVALID_SUBTYPES, "toplam"]
    assert tuple(table.loc["en", [*INVALID_SUBTYPES, "toplam"]]) == (0, 0, 1, 1, 2)
    assert tuple(table.loc["tr", [*INVALID_SUBTYPES, "toplam"]]) == (0, 1, 0, 0, 1)
