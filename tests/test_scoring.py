"""Puanlama kuralının testleri; Aşama Rehberi'ndeki 16 satırlık tablo ve elle yazılmış kayıtlar."""

import copy
import unicodedata

import pytest

from src.scoring import normalize, score, score_file

# Gerçek config.yaml okunmaz; etiketler aynı biçimde elle yazılır.
CFG = {
    "labels": {
        "tr": ["önce", "sonra", "belirlenemez"],
        "en": ["before", "after", "cannot be determined"],
    }
}

# Aşama Rehberi, Aşama 5 "Görmen gereken" tablosu: (cevap, dil, bulunan etiket, geçerli mi).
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
    """Rehberdeki tablonun her satırı birebir tutmalı."""
    assert score(response, lang, CFG) == (parsed, valid)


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
    assert score("sonra, sonra", "tr", CFG) == ("sonra", True)
    assert score("önce mi geldi, sonra mı? sonra", "tr", CFG) == ("", False)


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
