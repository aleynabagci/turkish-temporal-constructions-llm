"""Model cevaplarından etiketi otomatik bulan ve cevapları puanlayan fonksiyonlar.

Kural config.yaml'daki scoring.label_at_start ayarıyla seçilir: false → Rehber'in kuralı (cevapta
tek farklı etiket), true → Aşama 7 kuralı (ayrıca etiket, cevap satırından sonra ilk kelime).
"""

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


def label_pattern(label: str, lang: str) -> str:
    """Etiketi tam kelime olarak arayan düzenli ifadeyi döndürür."""
    # (?<!\w) ve (?!\w): etiketin iki yanında harf olmamalı; "önceden", "afterwards" eşleşmez.
    return r"(?<!\w)" + re.escape(normalize(label, lang)) + r"(?!\w)"


def strip_answer_cue(text: str, lang: str, cfg: dict) -> str:
    """Normalleştirilmiş cevabın başındaki cevap satırı kelimesini ("cevap", "answer") atar."""
    cue = normalize(cfg["prompts"]["answer_cue"][lang], lang)
    if text == cue or text.startswith(cue + " "):
        return text.removeprefix(cue).lstrip()
    return text


def score(response: str, lang: str, cfg: dict) -> tuple[str, bool]:
    """Cevapta metnin dilindeki etiketleri tam kelime olarak arar; (etiket, geçerli mi) döndürür."""
    text = normalize(response or "", lang)
    found = [label for label in cfg["labels"][lang] if re.search(label_pattern(label, lang), text)]
    # Tam olarak bir (farklı) etiket olmalı; hiç yoksa ya da birden fazlaysa geçersiz.
    if len(found) != 1:
        return "", False
    label = found[0]
    # Aşama 7 kuralı: etiket, baştaki "Cevap:"/"Answer:" atlandıktan sonra ilk kelime olmalı.
    # Böylece soruyu ("Did Ali arrive before Zeynep?") ya da ipucunu tekrar eden cevap geçersiz.
    if cfg["scoring"]["label_at_start"]:
        body = strip_answer_cue(text, lang, cfg)
        if not re.match(label_pattern(label, lang), body):
            return "", False
    return label, True


def score_file(responses: list[dict], cfg: dict) -> list[dict]:
    """Her cevap kaydının kopyasına parsed, valid ve correct ekler; ham cevaba dokunmaz."""
    scored = []
    for record in responses:
        parsed, valid = score(record["raw_response"], record["lang"], cfg)
        # Geçersiz cevaplar toplamda kalır ve yanlış sayılır.
        correct = valid and parsed == record["gold"]
        scored.append({**record, "parsed": parsed, "valid": valid, "correct": correct})
    return scored
