# Hata analizi

**Girdi:** `data/scored/full_scored.jsonl` (600 cevap) · **Notebook:** `notebooks/07_errors.ipynb` ·
**Tablolar:** `reports/errors.csv`, `reports/flips.csv` · **Grafik:** `figures/fig2_hatalar.png`

Sayılar ve örnekler `src/errors.py` ile üretildi; örnekler `pick_examples(..., seed=42)` ile
seçildi (her kategoriden 3). Kategori kuralları: `reports/asama-10.md`.

## Kategori sayıları (model × dil × koşul)

Her satır 50 metin. Yanlış = dört hata kategorisinin toplamı = 50 − doğru.

| Model | Dil | Koşul | Doğru | Ters çevirme | Tahmin yürütme | Aşırı temkin | Geçersiz | Yanlış |
|---|---|---|---|---|---|---|---|---|
| Kumru-2B | TR | A | 16 | 17 | 14 | 0 | 3 | **34** |
| Kumru-2B | TR | B | 14 | 14 | 11 | 0 | 11 | **36** |
| Kumru-2B | TR | C | 15 | 17 | 15 | 0 | 3 | **35** |
| Kumru-2B | EN | A | 0 | 0 | 0 | 0 | 50 | **50** |
| Kumru-2B | EN | B | 0 | 0 | 0 | 0 | 50 | **50** |
| Kumru-2B | EN | C | 0 | 0 | 0 | 0 | 50 | **50** |
| Qwen-7B | TR | A | 33 | 4 | 11 | 2 | 0 | **17** |
| Qwen-7B | TR | B | 21 | 15 | 14 | 0 | 0 | **29** |
| Qwen-7B | TR | C | 17 | 16 | 16 | 1 | 0 | **33** |
| Qwen-7B | EN | A | 34 | 6 | 9 | 1 | 0 | **16** |
| Qwen-7B | EN | B | 30 | 2 | 7 | 11 | 0 | **20** |
| Qwen-7B | EN | C | 37 | 3 | 10 | 0 | 0 | **13** |

## Koşullar arasında değişen vakalar

Aynı vaka, aynı model ve dilde üç koşulda: üçünde de doğru, koşula göre değişen, üçünde de yanlış
(50 vaka). `A✓ C✗`: A'da doğru, C'de yanlış; `A✗ C✓`: tersi (B için de aynı).

| Model | Dil | Hep doğru | Değişen | Hep yanlış | A✓ C✗ | A✗ C✓ | A✓ B✗ | A✗ B✓ |
|---|---|---|---|---|---|---|---|---|
| Kumru-2B | TR | 13 | 4 | 33 | 2 | 1 | 2 | 0 |
| Kumru-2B | EN | 0 | 0 | 50 | 0 | 0 | 0 | 0 |
| Qwen-7B | TR | 16 | 18 | 16 | 17 | 1 | 13 | 1 |
| Qwen-7B | EN | 20 | 25 | 5 | 6 | 9 | 10 | 6 |

## Modelin yazdığı etiketlerin dağılımı (model × dil × koşul)

Kaynak: `reports/answer_labels.csv`. Her satır 50 cevap. Etiket sütunları dilden bağımsız: önce = before,
sonra = after, belirlenemez = cannot be determined. Her hücrede doğru etiketi önce olan 17, sonra olan 17,
belirlenemez olan 16 vaka var; hep "önce" yazan bir model 17/50 doğru yapar.

| Model | Dil | Koşul | önce | sonra | belirlenemez | Geçersiz | Ters: sonra → önce | Ters: önce → sonra |
|---|---|---|---|---|---|---|---|---|
| Kumru-2B | TR | A | 47 | 0 | 0 | 3 | 17 | 0 |
| Kumru-2B | TR | B | 39 | 0 | 0 | 11 | 14 | 0 |
| Kumru-2B | TR | C | 47 | 0 | 0 | 3 | 17 | 0 |
| Kumru-2B | EN | A | 0 | 0 | 0 | 50 | 0 | 0 |
| Kumru-2B | EN | B | 0 | 0 | 0 | 50 | 0 | 0 |
| Kumru-2B | EN | C | 0 | 0 | 0 | 50 | 0 | 0 |
| Qwen-7B | TR | A | 27 | 16 | 7 | 0 | 4 | 0 |
| Qwen-7B | TR | B | 46 | 2 | 2 | 0 | 15 | 0 |
| Qwen-7B | TR | C | 48 | 1 | 1 | 0 | 16 | 0 |
| Qwen-7B | EN | A | 15 | 27 | 8 | 0 | 1 | 5 |
| Qwen-7B | EN | B | 17 | 13 | 20 | 0 | 1 | 1 |
| Qwen-7B | EN | C | 27 | 17 | 6 | 0 | 3 | 0 |

## Kategoriler ve örnekler

### Doğru (`dogru`)

Geçerli ve doğru etiketle aynı. Toplam: 217 cevap.

**Örnek 1** – `V024-tr-A` · Kumru-2B

```text
Kaan, Umut'tan önce geldi. Umut, Ece'den önce geldi.
Soru: Kaan, Ece'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `önce`
- Modelin ham cevabı: `önce`

**Örnek 2** – `V039-tr-C` · Kumru-2B

```text
Ali gelmeden önce Kaan geldi. Zeynep gelmeden önce Selin geldi. Kaan gelmeden önce Selin geldi.
Soru: Selin, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `önce`
- Modelin ham cevabı: `önce`

**Örnek 3** – `V038-en-C` · Qwen-7B

```text
Before Burcu arrived, Kaan arrived. Before Zeynep arrived, Umut arrived. Before Burcu arrived, Zeynep arrived.
Question: Did Umut arrive before or after Burcu? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `before`
- Modelin ham cevabı: `before`

600 cevabın 217'si doğru: Qwen-7B'de 172 (TR 71, EN 101), Kumru-2B'de 45 (hepsi Türkçe). Doğru cevaplar koşullara eşit dağılmıyor. Qwen'in Türkçe doğruları A'dan C'ye 33 → 21 → 17'ye düşüyor, İngilizcede böyle bir düşüş görülmüyor (34 / 30 / 37).

### Ters çevirme (`ters_cevirme`)

Doğru etiket önce/sonra, model tersini yazmış. Toplam: 94 cevap.

**Örnek 1** – `V005-tr-A` · Kumru-2B

```text
Deniz, Ece'den önce geldi. Ece, Zeynep'ten önce geldi.
Soru: Zeynep, Deniz'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `sonra`
- Modelin ham cevabı: `önce`

**Örnek 2** – `V012-tr-C` · Kumru-2B

```text
Burcu gelmeden önce Mert geldi. Deniz gelmeden önce Burcu geldi.
Soru: Deniz, Mert'ten önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `sonra`
- Modelin ham cevabı: `önce`

**Örnek 3** – `V040-tr-C` · Qwen-7B

```text
Deniz gelmeden önce Cem geldi. Zeynep gelmeden önce Cem geldi. Ece gelmeden önce Mert geldi. Zeynep gelmeden önce Ece geldi.
Soru: Zeynep, Mert'ten önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `sonra`
- Modelin ham cevabı: `önce`

Toplam 94 cevap. Qwen-7B'de Türkçe ters çevirme A'da 4 iken B'de 15'e, C'de 16'ya çıkıyor; İngilizcede 6 / 2 / 3'te kalıyor. Qwen'in Türkçedeki doğruluk düşüşünün büyük kısmı bu kategoriden geliyor. Ancak Türkçedeki ters çevirmelerin hepsi aynı yönde: doğru cevap "sonra" iken model "önce" yazmış (Qwen 4 + 15 + 16, Kumru 17 + 14 + 17); "önce" → "sonra" yönünde hiç yok. İngilizcede iki yön de var (before → after 6, after → before 5). Yapıyı ters okuyan bir modelin iki yönde de hata yapması beklenirdi. Bu yüzden Türkçedeki artış, yapıyı ters okumaktan çok, iki zarf-fiil yapısında (-dikten sonra, -meden önce) "önce" etiketine çökmeye benziyor: Qwen Türkçede A'da 50 cevabın 27'sinde "önce" yazarken B'de 46'sında, C'de 48'inde yazıyor. Bu çökme de yapıya bağlı: B cümlelerinde "sonra" kelimesi geçtiği hâlde model "önce" diyor, yani yalnızca cümledeki kelimeyi kopyalamıyor. Beklediğimiz "C'de B'den belirgin şekilde fazla" deseni görülmedi (16'ya 15). İki koşulda da model neredeyse her zaman "önce" yazdığı için bu fark beklenmez. Kumru'da ters çevirme koşuldan bağımsız (17 / 14 / 17): Kumru geçerli Türkçe cevaplarının hepsinde (133/133) "önce" yazmış. Seçilen örneklerin üçünde de doğru cevap "sonra" iken model "önce" yazmış.

### Tahmin yürütme (`tahmin_yurutme`)

Doğru etiket belirlenemez, model önce/sonra yazmış. Toplam: 107 cevap.

**Örnek 1** – `V003-tr-C` · Kumru-2B

```text
Kaan gelmeden önce Cem geldi. Kaan gelmeden önce Selin geldi.
Soru: Cem, Selin'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `belirlenemez`
- Modelin ham cevabı: `önce`

**Örnek 2** – `V011-tr-A` · Kumru-2B

```text
Selin, Ece'den önce geldi. Selin, Ali'den önce geldi.
Soru: Ece, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `belirlenemez`
- Modelin ham cevabı: `önce`

**Örnek 3** – `V018-en-C` · Qwen-7B

```text
Before Kaan arrived, Ece arrived. Before Deniz arrived, Mert arrived. Before Deniz arrived, Ece arrived. Before Kaan arrived, Mert arrived.
Question: Did Deniz arrive before or after Kaan? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `cannot be determined`
- Modelin ham cevabı: `before`

En sık hata kategorisi (107 cevap). Her hücrede doğru cevabı "belirlenemez" olan 16 vaka var. Qwen bu 96 vakanın 67'sinde önce ya da sonra yazmış; TR-C'de 16 vakanın 16'sında. Kumru Türkçede 48 vakanın 40'ında tahmin yürütmüş. Bu desen iki dilde ve üç koşulda da görülüyor. İngilizcede cümle yapısından çok, bilginin yetmediğini fark etmeme sorunu olarak görünüyor. Türkçede ise aynı "önce" eğilimi de işin içinde: Qwen'in Türkçedeki 41 tahmin yürütmesinin 36'sında, Kumru'nun 40 tahmin yürütmesinin hepsinde yazılan etiket "önce".

### Aşırı temkin (`asiri_temkin`)

Doğru etiket önce/sonra, model belirlenemez yazmış. Toplam: 15 cevap.

**Örnek 1** – `V002-tr-C` · Qwen-7B

```text
Kaan gelmeden önce Ece geldi. Zeynep gelmeden önce Kaan geldi.
Soru: Zeynep, Ece'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
Cevap:
```

- Doğru cevap: `sonra`
- Modelin ham cevabı: `belirlenemez`

**Örnek 2** – `V002-en-B` · Qwen-7B

```text
After Ece arrived, Kaan arrived. After Kaan arrived, Zeynep arrived.
Question: Did Zeynep arrive before or after Ece? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `after`
- Modelin ham cevabı: `cannot be determined`

**Örnek 3** – `V037-en-B` · Qwen-7B

```text
After Zeynep arrived, Deniz arrived. After Deniz arrived, Burcu arrived. After Zeynep arrived, Selin arrived. After Selin arrived, Ece arrived.
Question: Did Ece arrive before or after Zeynep? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `after`
- Modelin ham cevabı: `cannot be determined`

Az görülen bir kategori (15 cevap, hepsi Qwen). 11'i EN-B'de toplanıyor. Örneklerde iki adımlık basit bir zincir (Ece → Kaan → Zeynep) olduğu hâlde model "cannot be determined" yazmış. Diğer hücrelerde 0–2 arasında. Bu yüzden yalnızca EN-B için tekrarlayan bir desenden söz edilebilir; nedenini bu veriyle söyleyemiyoruz.

### Geçersiz (`gecersiz`)

Puanlama kuralı (`only_label`) etiketi bulamamış (`valid = false`). Toplam: 167 cevap.

**Örnek 1** – `V002-en-B` · Kumru-2B, geçersiz alt türü: `aciklama_uzun`

```text
After Ece arrived, Kaan arrived. After Kaan arrived, Zeynep arrived.
Question: Did Zeynep arrive before or after Ece? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `after`
- Modelin ham cevabı: `After Ece arrived, Kaan arrived.`

**Örnek 2** – `V009-en-A` · Kumru-2B, geçersiz alt türü: `aciklama_uzun`

```text
Mert arrived before Umut. Selin arrived before Mert. Ece arrived before Ali.
Question: Did Ece arrive before or after Selin? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `cannot be determined`
- Modelin ham cevabı: `Did Ece arrive before Selin? Do not repeat the question.`

**Örnek 3** – `V049-en-C` · Kumru-2B, geçersiz alt türü: `aciklama_uzun`

```text
Before Ali arrived, Selin arrived. Before Cem arrived, Ali arrived. Before Cem arrived, Umut arrived. Before Cem arrived, Ece arrived.
Question: Did Selin arrive before or after Cem? Do not repeat the question. Write only one of these: before, after, cannot be determined.
Answer:
```

- Doğru cevap: `before`
- Modelin ham cevabı: `Before Cem arrived, Selin arrived.`

167 cevabın hepsi Kumru'ya ait; İngilizcedeki 150 cevabın tamamı geçersiz. Örneklerde Kumru etiket yazmak yerine ipucu cümlelerinden birini ya da soruyu tekrar ediyor. Bir örnekte (V049-en-C) doğru bir çıkarımı cümle olarak yazmış ama etiket vermemiş. Türkçedeki geçersizlerin çoğu B'de (11); bunların 5'i "E" gibi etiketsiz kısa cevaplar. Bu yüzden Kumru'nun İngilizce sonuçları yapı karşılaştırmasında kullanılamıyor.

## Hipotezler

### H1

*Hipotez: Türkçede doğruluk en yüksek "-den önce" (A) koşulunda, en düşük "-meden önce" (C) koşulunda olacak.*

Qwen-7B'de destekleniyor. Türkçede doğruluk A'da en yüksek (33/50), C'de en düşük (17/50); B arada kalıyor (21/50). Aynı 50 vakadan 17'si A'da doğruyken C'de yanlışa dönüyor, tersi yalnızca 1 vaka. Hipotez yalnızca doğruluk sırasını öngördüğü için bu karar değişmiyor. Ama düşüşün mekanizması yapıyı ters okuma değil, zarf-fiil yapılarında "önce" etiketine çökme gibi görünüyor: Qwen TR-B'de 50 cevabın 46'sında, TR-C'de 48'inde "önce" yazıyor (TR-A'da 27). Türkçedeki ters çevirmelerin hepsi sonra → önce yönünde. TR-C doğruluğu (17/50), hep "önce" yazan bir modelin skoruna (taban çizgisi) eşit. Kumru-2B'de desteklenmiyor: koşullar arasında fark yok (16 / 14 / 15) ve üçü de en sık etiket taban çizgisinin (%34) altında. Kumru'nun cevapları yapıdan çok etiket eğilimine bağlı görünüyor (133 geçerli Türkçe cevabının hepsi "önce").

### H2

*Hipotez: A, B ve C arasındaki fark Türkçede İngilizceden daha büyük olacak.*

Qwen-7B'de destekleniyor. Türkçede A'dan C'ye 16 vakalık düşüş var; İngilizcede ise C, A'dan 3 vaka yüksek (34 → 37). Ters çevirme de yalnızca Türkçede, B ve C koşullarında artıyor ve hep sonra → önce yönünde. Yani fark, yapıyı ters okumaktan çok Türkçe zarf-fiil yapılarında "önce" etiketine çökmeden geliyor gibi görünüyor (Qwen Türkçede "önce" yazılan cevaplar: A 27, B 46, C 48). Kumru'da test edilemiyor, çünkü İngilizce cevaplarının hepsi geçersiz.

### H3

*Hipotez: Türkçe uyarlanmış model, çok dilli modele göre yapılar arasında daha az fark gösterecek.*

Test edilemiyor. Kumru'nun koşullar arası farkı küçük (en fazla 2 vaka), ama bunun nedeni yapılara dayanıklılık değil: doğruluğu her koşulda taban çizgisinin altında ve İngilizcede hiç geçerli cevabı yok. Ayrıca modeller arasındaki boyut farkı (2B / 7B) planladığımızdan büyük. Bu yüzden "Türkçe uyarlanmış model daha az fark gösteriyor" diyemiyoruz. Kumru'nun "önce" eğilimi bu kararı güçlendiriyor: 133 geçerli Türkçe cevabının hepsinde "önce" yazmış ve 45 doğru cevabının hepsi doğru etiketi "önce" olan vakalar. Koşullar arasındaki küçük fark, yapılara dayanıklılıktan değil, her koşulda aynı etiketi yazmasından geliyor.

### H4

*Hipotez: "Belirlenemez" vakalarında modeller sık sık tahmin yürütecek.*

Destekleniyor. Doğru cevabı "belirlenemez" olan vakalarda Qwen 96 cevabın 67'sinde, Kumru Türkçede 48 cevabın 40'ında önce ya da sonra yazmış. Tahmin yürütme toplamda en sık hata kategorisi (107 cevap) ve iki dilde de görülüyor.
