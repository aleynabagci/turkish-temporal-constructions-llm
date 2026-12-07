# Aşama 5 – Otomatik puanlama

**Yazan:** Aleyna · **Dal:** `asama-05-puanlama`

## Ne yapıldı

- `src/scoring.py`: üç fonksiyon.
  - `normalize(text, lang)`: cevabı dile uygun küçük harfe çevirir (Türkçede önce `İ → i`,
    `I → ı`), noktalamayı boşluğa çevirir, fazla boşluğu siler.
  - `score(response, lang, cfg)`: metnin dilindeki etiketleri `config.yaml`'daki `labels`'tan
    okuyup tam kelime olarak arar (`(?<!\w)etiket(?!\w)`); tam olarak bir etiket varsa
    `(etiket, True)`, yoksa ya da birden fazla farklı etiket varsa `("", False)` döndürür.
  - `score_file(responses, cfg)`: her cevap kaydının kopyasına `parsed`, `valid`, `correct`
    ekler; `correct = valid and parsed == gold`. Ham cevaba ve girdi listesine dokunmaz.
- `tests/test_scoring.py`: Rehber'deki 16 satırlık tablo birebir (`parametrize`), Rehber'in
  `score_file` testi ve 4 ek test (Türkçe büyük İ, noktalama, etiket tekrarı ve soru tekrarı,
  geçerli ama yanlış cevap). Testler gerçek dosya okumaz; etiketler elle yazılmış bir `CFG`
  sözlüğündedir.
- `notebooks/03_scoring.ipynb`: kuralın Markdown anlatımı (README buradan çıkacak),
  normalleştirme örnekleri, 16 satırlık tablo (beklenen ve bulunan yan yana), `score_file`
  örneği, kontrol hücresi.

## Neden

Modeller her zaman tek kelime yazmaz ("Sonra.", "Cevap: önce", "Deniz, Ali'den sonra geldi.").
Hoca puanlamanın otomatik olmasını, kuralın tam deneyden önce tanımlanıp test edilmesini ve
cevapların elle düzeltilmemesini istiyor. Bir etiket başka bir kelimenin içinde eşleşmemeli
("önce" / "önceden"; hocanın örneği "kuzey" / "kuzeybatı").

- **Türkçe büyük İ:** Python'da `"İ".lower()` `i` + görünmeyen nokta (U+0307) üretir;
  `"BELİRLENEMEZ".lower()` ekranda doğru görünür ama `"belirlenemez"` ile eşleşmez. Bu yüzden
  Türkçede önce elle değiştirilir. İngilizcede değiştirme yapılmaz (`"DETERMINED"` bozulurdu).
- **Geçersiz = yanlış:** Geçersiz cevaplar paydadan çıkarılsaydı doğruluk olduğundan iyi
  görünürdü; toplamda kalır ve yanlış sayılır.

## Sonuçlar

| Kontrol | Sonuç |
|---|---|
| Rehber'in 16 satırlık tablosu | 16/16 tutuyor (`BELİRLENEMEZ` dahil) |
| "önceden", "afterwards" | Geçersiz (tam kelime araması) |
| İki etiketli cevaplar ("Önce mi sonra mı bilemiyorum", "before or after") | Geçersiz |
| İngilizce metne Türkçe cevap ("sonra") | Geçersiz |
| `score_file` | Ham cevap ve girdi listesi değişmiyor; geçersizlerde `correct = false` |
| pytest | 45/45 (23'ü bu aşamanın) |
| black / flake8 | Temiz (notebook dahil) |
| Notebook | `nbconvert --execute` ile baştan sona hatasız |

**Testlerin gerçekten hata yakaladığının sınanması:** Kod bellekte bilerek üç şekilde
bozuldu; her bozmayı en az iki test yakaladı:

| Bozma | Yakalayan testler |
|---|---|
| Türkçe `İ → i` değiştirmesi kaldırıldı | `BELİRLENEMEZ` satırı, `test_turkish_capital_i` |
| Tam kelime yerine "içinde geçiyor mu" | `önceden`, `afterwards` satırları |
| Birden fazla etiket geçerli sayıldı (ilki alındı) | İki "iki etiket" satırı, `test_repeated_and_echoed_labels` |

## Değişen dosyalar

- `src/scoring.py` (yeni)
- `tests/test_scoring.py` (yeni)
- `notebooks/03_scoring.ipynb` (yeni)
- `reports/asama-05.md` (bu dosya)

## Sorunlar ve çözümleri

- **Aynı etiketin tekrarı (karar):** Rehber "birden fazla etiket varsa geçersiz" diyor ama aynı
  etiketin iki kez geçmesini ("sonra, sonra") açıkça ele almıyor. Kural "birden fazla **farklı**
  etiket" olarak uygulandı: tekrar eden tek etiket geçerlidir, çünkü cevap belirsiz değildir.
  Bunu bir test sınıyor.
- **Soruyu tekrar eden cevap:** "önce mi geldi, sonra mı? sonra" iki farklı etiket içerdiği için
  geçersiz. Rehber'e göre bu kuralın bir sonucudur; düzeltilmedi, testle belgelendi.
- **Boş cevap:** `raw_response` boş metin ya da `None` gelirse `score` onu boş metin gibi işler ve
  geçersiz sayar; hata vermez.
- **black ve notebook:** `black[jupyter]` artık kurulu olduğu için notebook doğrudan denetlendi;
  100 karakteri aşan bir `print` satırını black böldü (yalnızca biçim).
- **Tablonun iki kopyası:** 16 satırlık tablo hem testte hem notebook'ta yazılı; Rehber ikisini de
  istiyor ve notebook'un `tests/` altından kod içe aktarması alışılmış değil.
- **Unicode NFD biçimi (NFC normalleştirme eklendi):** Aynı harf Unicode'da iki biçimde
  yazılabilir. NFD biçiminde "ö", "o" ve birleşik iki nokta işareti (U+0308) olarak iki parça
  hâlinde gelir. `normalize` bu işareti noktalama sanıp siliyordu, bu yüzden "önce" `"o nce"`
  oluyor ve geçersiz sayılıyordu. "İ" de NFD'de "I" ve birleşik nokta (U+0307) olarak geldiği için
  `I → ı` değiştirmesine takılıyor ve "BELİRLENEMEZ" bozuluyordu. Çözüm olarak `normalize`'ın en
  başına, `İ → i` / `I → ı` değiştirmesinden önce `unicodedata.normalize("NFC", text)` eklendi.
  Bu satır harfleri tek parçaya birleştirir. `test_nfd_once` ve `test_nfd_belirlenemez` testleri
  NFD biçimindeki "önce" ve "BELİRLENEMEZ" cevaplarının TR'de doğru etiketle geçerli sayıldığını
  sınıyor. Düzeltmeden önce iki cevap da `("", False)` veriyordu.

## Açık sorular

1. Aynı etiketin tekrarını geçerli sayma kararı (yukarıda) uygun mu? Pilotta (Aşama 7) böyle bir
   cevap gelirse birlikte gözle bakılabilir.
2. Kural bu aşamadan sonra değiştirilmez. Pilotta gözle okunan bir cevapta puanlama farklı karar
   verirse yalnızca pilot sırasında düzeltilir, testler güncellenir ve `pilot.md`'ye yazılır.
