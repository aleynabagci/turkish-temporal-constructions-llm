"""Puanlama kuralının testleri; Aşama Rehberi'ndeki 16 satırlık tablo ve elle yazılmış kayıtlar."""

import copy
import unicodedata

import pytest

from src.scoring import normalize, score, score_file, strip_answer_cue

# Gerçek config.yaml okunmaz; etiketler, cevap satırı ve kural seçimi aynı biçimde elle yazılır.
LABELS = {
    "tr": ["önce", "sonra", "belirlenemez"],
    "en": ["before", "after", "cannot be determined"],
}
PROMPTS = {"answer_cue": {"tr": "Cevap:", "en": "Answer:"}}
# Projede kullanılan kural (Pilot 3'ten sonra): cevap yalnızca bir etiket.
CFG = {"labels": LABELS, "prompts": PROMPTS, "scoring": {"rule": "only_label"}}
# Önceki kurallar – Pilot 1 ve Pilot 2 sonuçlarını yeniden üretmek için.
CFG_REHBER = {"labels": LABELS, "prompts": PROMPTS, "scoring": {"rule": "rehber"}}
CFG_START = {"labels": LABELS, "prompts": PROMPTS, "scoring": {"rule": "label_at_start"}}

# Aşama Rehberi, Aşama 5 "Görmen gereken" tablosu: (cevap, dil, bulunan etiket, geçerli mi).
# rule: rehber iken birebir tutmalı.
RULE_TABLE = [
    ("sonra", "tr", "sonra", True),
    ("Sonra.", "tr", "sonra", True),
    ("ÖNCE", "tr", "önce", True),
    ("Cevap: önce", "tr", "önce", True),
    ("**önce**", "tr", "önce", True),
    ("BELİRLENEMEZ", "tr", "belirlenemez", True),
    ("Deniz, Ali'den sonra geldi.", "tr", "sonra", True),
    ("önceden", "tr", "", False),
    ("Önce mi sonra mı bilemiyorum", "tr", "", False),  # iki etiket
    ("", "tr", "", False),
    ("After.", "en", "after", True),
    ("CANNOT BE DETERMINED", "en", "cannot be determined", True),
    ("It cannot be determined.", "en", "cannot be determined", True),
    ("before or after", "en", "", False),  # iki etiket
    ("afterwards", "en", "", False),
    ("sonra", "en", "", False),  # yanlış dil
]


@pytest.mark.parametrize(("response", "lang", "parsed", "valid"), RULE_TABLE)
def test_rule_table(response: str, lang: str, parsed: str, valid: bool) -> None:
    """Rehberdeki tablonun her satırı Rehber kuralıyla birebir tutmalı."""
    assert score(response, lang, CFG_REHBER) == (parsed, valid)


# Pilot 2 kuralı: etiket, baştaki "Cevap:"/"Answer:" atlandıktan sonra ilk kelime olmalı.
START_TABLE = [
    ("sonra", "tr", "sonra", True),
    ("Sonra.", "tr", "sonra", True),
    ("ÖNCE", "tr", "önce", True),
    ("Cevap: önce", "tr", "önce", True),
    ("**Cevap:** Sonra", "tr", "sonra", True),
    ("**önce**", "tr", "önce", True),
    ("BELİRLENEMEZ", "tr", "belirlenemez", True),
    ("Deniz, Ali'den sonra geldi.", "tr", "", False),  # cümleli cevap: etiket başta değil
    ("önceden", "tr", "", False),
    ("Önce mi sonra mı bilemiyorum", "tr", "", False),  # iki etiket
    ("önce, ama belki sonra", "tr", "", False),  # etiket başta ama iki etiket var
    ("", "tr", "", False),
    ("Cevap:", "tr", "", False),  # yalnızca cevap satırı
    ("Cevap: after", "tr", "", False),  # yanlış dil
    # Pilot 1, P05-tr-A: Kumru ipuçlarını tekrar ediyor.
    ("Kaan, Selin'den önce geldi. Selin, Umut'tan önce geldi.", "tr", "", False),
    ("After.", "en", "after", True),
    ("Answer: after", "en", "after", True),
    ("CANNOT BE DETERMINED", "en", "cannot be determined", True),
    ("It cannot be determined.", "en", "", False),  # cümleli cevap
    ("Did Ali arrive before Zeynep?", "en", "", False),  # Pilot 1, P01-en-A: soru tekrarı
    ("Answer: Did Ali arrive before Zeynep?", "en", "", False),
    ("before or after", "en", "", False),
    ("afterwards", "en", "", False),
    ("answering: before", "en", "", False),  # "answer" ile başlayan başka kelime atlanmaz
    ("sonra", "en", "", False),  # yanlış dil
]


@pytest.mark.parametrize(("response", "lang", "parsed", "valid"), START_TABLE)
def test_start_table(response: str, lang: str, parsed: str, valid: bool) -> None:
    """Pilot 2 kuralının (label_at_start) tablosu birebir tutmalı."""
    assert score(response, lang, CFG_START) == (parsed, valid)


# Proje kuralı (only_label): cevap satırı, noktalama ve boşluk dışında yalnızca bir etiket.
ONLY_TABLE = [
    ("sonra", "tr", "sonra", True),
    ("Sonra.", "tr", "sonra", True),
    ("ÖNCE", "tr", "önce", True),
    ("  önce \n", "tr", "önce", True),
    ("Cevap: önce", "tr", "önce", True),
    ("**Cevap:** Sonra", "tr", "sonra", True),
    ("**önce**", "tr", "önce", True),
    ("BELİRLENEMEZ", "tr", "belirlenemez", True),
    ("Belirlenemez.", "tr", "belirlenemez", True),
    ("sonra, sonra", "tr", "", False),  # yalnızca bir etiket olmalı
    ("Deniz, Ali'den sonra geldi.", "tr", "", False),  # cümleli cevap
    ("önce geldi", "tr", "", False),
    ("önceden", "tr", "", False),
    ("Önce mi sonra mı bilemiyorum", "tr", "", False),
    ("", "tr", "", False),
    ("Cevap:", "tr", "", False),
    ("Cevap: Cevap: önce", "tr", "", False),  # cevap satırı yalnızca bir kez atlanır
    ("sözcüklerden-belirlenemez", "tr", "", False),  # Pilot 2, Qwen-3B
    ("Cevap: after", "tr", "", False),  # yanlış dil
    ("After.", "en", "after", True),
    ("Answer: after", "en", "after", True),
    ("CANNOT BE DETERMINED", "en", "cannot be determined", True),
    ("Cannot be determined.", "en", "cannot be determined", True),
    ("It cannot be determined.", "en", "", False),
    # İpucu tekrarları üç koşulda da geçersiz (label_at_start'ta B ve C geçerli sayılıyordu).
    ("Ali arrived before Umut.", "en", "", False),  # A kalıbı
    ("After Ali arrived, Umut arrived.", "en", "", False),  # B kalıbı
    ("Before Ali arrived, Umut arrived.", "en", "", False),  # C kalıbı (Pilot 1, P04-en-C)
    ("Did Ali arrive before Zeynep?", "en", "", False),  # soru tekrarı
    ("before or after", "en", "", False),
    ("afterwards", "en", "", False),
    ("sonra", "en", "", False),  # yanlış dil
]


@pytest.mark.parametrize(("response", "lang", "parsed", "valid"), ONLY_TABLE)
def test_only_label_table(response: str, lang: str, parsed: str, valid: bool) -> None:
    """Proje kuralının (only_label) tablosu birebir tutmalı."""
    assert score(response, lang, CFG) == (parsed, valid)


def test_clue_echo_same_in_all_conditions() -> None:
    """İpucu tekrarı: label_at_start koşula göre farklı, only_label hep aynı karar verir."""
    echoes = [
        "Ali arrived before Umut.",
        "After Ali arrived, Umut arrived.",
        "Before Ali arrived, Umut arrived.",
    ]
    assert [score(e, "en", CFG_START)[1] for e in echoes] == [False, True, True]
    assert [score(e, "en", CFG)[1] for e in echoes] == [False, False, False]


def test_unknown_rule() -> None:
    """config'de bilinmeyen bir kural adı sessizce geçmemeli."""
    with pytest.raises(AssertionError):
        score("önce", "tr", {**CFG, "scoring": {"rule": "yanlis"}})


def test_strip_answer_cue() -> None:
    """Yalnızca baştaki tam "cevap"/"answer" kelimesi atılır."""
    assert strip_answer_cue("cevap önce", "tr", CFG) == "önce"
    assert strip_answer_cue("cevap", "tr", CFG) == ""
    assert strip_answer_cue("önce cevap", "tr", CFG) == "önce cevap"
    assert strip_answer_cue("answering before", "en", CFG) == "answering before"


def test_turkish_capital_i() -> None:
    """Düz lower() "BELİRLENEMEZ"i bozar; normalize İ -> i değiştirmesiyle doğru sonuç verir."""
    assert "BELİRLENEMEZ".lower() != "belirlenemez"  # Python'un davranışı: tuzak gerçek
    assert normalize("BELİRLENEMEZ", "tr") == "belirlenemez"
    assert normalize("ISIK", "tr") == "ısık"
    # İngilizcede değiştirme yapılmaz.
    assert normalize("DETERMINED", "en") == "determined"


def test_nfd_once() -> None:
    """NFD'de "ö" iki parçadır ("o" + birleşik iki nokta); işaret silinmemeli."""
    response = unicodedata.normalize("NFD", "önce")
    assert response != "önce"  # gerçekten iki parçalı biçim
    assert score(response, "tr", CFG) == ("önce", True)


def test_nfd_belirlenemez() -> None:
    """NFD'de "İ" = "I" + birleşik nokta; I -> ı değiştirmesinden önce birleştirilmeli."""
    response = unicodedata.normalize("NFD", "BELİRLENEMEZ")
    assert response != "BELİRLENEMEZ"  # gerçekten iki parçalı biçim
    assert score(response, "tr", CFG) == ("belirlenemez", True)


def test_normalize_punctuation_and_spaces() -> None:
    """Noktalama boşluğa çevrilir, fazla boşluklar silinir."""
    assert normalize("  **Cevap:**   önce!! ", "tr") == "cevap önce"


def test_repeated_and_echoed_labels() -> None:
    """Aynı etiketin tekrarı geçerli; soruyu tekrar eden cevap iki etiket içerdiği için geçersiz."""
    for cfg in (CFG_REHBER, CFG_START):
        assert score("sonra, sonra", "tr", cfg) == ("sonra", True)
        assert score("önce mi geldi, sonra mı? sonra", "tr", cfg) == ("", False)
    # only_label'da tekrar da geçersiz: cevap yalnızca bir etiket olmalı.
    assert score("sonra, sonra", "tr", CFG) == ("", False)


def test_score_file() -> None:
    """gold = sonra olan iki kayıt: biri doğru, öteki geçersiz ve yanlış; ham cevap değişmez."""
    records = [
        {"prompt_id": "T01-tr-A", "lang": "tr", "gold": "sonra", "raw_response": "Sonra."},
        {"prompt_id": "T01-tr-B", "lang": "tr", "gold": "sonra", "raw_response": "bilmiyorum"},
    ]
    original = copy.deepcopy(records)
    scored = score_file(records, CFG)

    assert scored[0]["parsed"] == "sonra"
    assert scored[0]["valid"] is True and scored[0]["correct"] is True
    assert scored[1]["parsed"] == ""
    assert scored[1]["valid"] is False and scored[1]["correct"] is False
    # Ham cevap ve öteki alanlar aynen korunur; girdi listesi değişmez.
    assert [r["raw_response"] for r in scored] == ["Sonra.", "bilmiyorum"]
    assert all(s[k] == r[k] for s, r in zip(scored, original) for k in r)
    assert records == original


def test_valid_but_wrong() -> None:
    """Geçerli ama gold'dan farklı cevap yanlış sayılır."""
    record = {"lang": "en", "gold": "after", "raw_response": "Before."}
    [scored] = score_file([record], CFG)
    assert (scored["parsed"], scored["valid"], scored["correct"]) == ("before", True, False)
