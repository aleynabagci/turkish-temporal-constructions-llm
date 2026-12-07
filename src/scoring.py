"""Model cevaplarından etiketi otomatik bulan ve cevapları puanlayan fonksiyonlar."""

import re
import unicodedata

# Noktalama: harf, rakam, alt çizgi ve boşluk dışındaki her karakter ("." "," "*" "'" "?" ...).
PUNCTUATION = re.compile(r"[^\w\s]")
SPACES = re.compile(r"\s+")


def normalize(text: str, lang: str) -> str:
    """Cevabı dile uygun küçük harfe çevirir, noktalamayı ve fazla boşluğu temizler."""
    # NFD'de "ö" = "o" + birleşik iki nokta; bu işaret noktalama sanılıp silinirdi.
    # NFC ile harf tek parçaya birleştirilir; İ -> i değiştirmesinden önce yapılmalı.
    text = unicodedata.normalize("NFC", text)
    if lang == "tr":
        # Python'da "İ".lower() "i" + görünmeyen nokta üretir; "BELİRLENEMEZ" eşleşmezdi.
        # Bu yüzden Türkçede önce İ -> i, I -> ı değiştirilir, sonra lower() uygulanır.
        text = text.replace("İ", "i").replace("I", "ı")
    # İngilizcede değiştirme yapılmaz: "DETERMINED" içindeki I, ı olursa kelime bozulur.
    text = text.lower()
    text = PUNCTUATION.sub(" ", text)
    return SPACES.sub(" ", text).strip()


def score(response: str, lang: str, cfg: dict) -> tuple[str, bool]:
    """Cevapta metnin dilindeki etiketleri tam kelime olarak arar; (etiket, geçerli mi) döndürür."""
    text = normalize(response or "", lang)
    found = []
    for label in cfg["labels"][lang]:
        # (?<!\w) ve (?!\w): etiketin iki yanında harf olmamalı; "önceden", "afterwards" eşleşmez.
        pattern = r"(?<!\w)" + re.escape(normalize(label, lang)) + r"(?!\w)"
        if re.search(pattern, text):
            found.append(label)
    # Tam olarak bir (farklı) etiket varsa geçerli; hiç yoksa ya da birden fazlaysa geçersiz.
    if len(found) == 1:
        return found[0], True
    return "", False


def score_file(responses: list[dict], cfg: dict) -> list[dict]:
    """Her cevap kaydının kopyasına parsed, valid ve correct ekler; ham cevaba dokunmaz."""
    scored = []
    for record in responses:
        parsed, valid = score(record["raw_response"], record["lang"], cfg)
        # Geçersiz cevaplar toplamda kalır ve yanlış sayılır.
        correct = valid and parsed == record["gold"]
        scored.append({**record, "parsed": parsed, "valid": valid, "correct": correct})
    return scored
