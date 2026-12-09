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

(Yorum: Miray yazacak)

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

(Yorum: Miray yazacak)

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

(Yorum: Miray yazacak)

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

(Yorum: Miray yazacak)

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

(Yorum: Miray yazacak)

## Hipotezler

### H1

(Yorum: Miray yazacak)

### H2

(Yorum: Miray yazacak)

### H3

(Yorum: Miray yazacak)

### H4

(Yorum: Miray yazacak)
