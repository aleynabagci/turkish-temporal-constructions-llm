# Aşama 9 – Sonuç tabloları

**Yazan:** Aleyna · **Dal:** `asama-09-sonuclar` · **Notebook:** `notebooks/06_results.ipynb`

## Ne yapıldı

- `src/analysis.py`: Rehber'in beş fonksiyonu (`results_table`, `label_distribution`,
  `majority_baseline`, `paired_table`, `plot_accuracy`) ve yardımcılar (`paired_all`, `gold_counts`,
  `case_attributes`, `breakdown_table`, `write_csv`).
- `tests/test_analysis.py`: Rehber'in elle yazılmış örnekleri (4 kayıt → 1/4 doğru, 1 geçersiz;
  3 önce + 2 sonra → 0,6; 4 vakalık eşlenik örnek) ve sıralama, CSV ve grafik testleri.
  Gerçek veri okunmaz.
- 600 cevap dondurulmuş `score_file` ile (`scoring.rule: only_label`) puanlandı; kural değişmedi,
  ham cevaplar (`data/responses/`) değişmedi.

| Çıktı | İçerik |
|---|---|
| `data/scored/full_scored.jsonl` | 600 satır (Kumru 300 + Qwen-7B 300); cevap alanları + `parsed`, `valid`, `correct` |
| `reports/results.csv` | 12 satır: `model, lang, condition, n_total, n_correct, accuracy, n_invalid` |
| `reports/label_distribution.csv` | Doğru etiket başına vaka sayısı ve oranı |
| `reports/paired.csv` | 12 satır: model × dil × koşul çifti (A–B, A–C, B–C), dört sayı |
| `figures/fig1_dogruluk.png` | 2 panel (Kumru, Qwen-7B), 12 çubuk, %34'te kesikli çizgi |

CSV dosyaları UTF-8 (BOM'lu, Excel'de Türkçe karakterler düzgün görünsün diye) ve LF satır sonuyla
yazıldı (`reports/denklik.csv` ile aynı).

## Kontroller

| Kontrol | Beklenen | Sonuç |
|---|---|---|
| Puanlanmış dosya | 600 satır | ✅ 600 |
| Ham cevaplar | değişmemiş | ✅ |
| Sonuç tablosu | 12 satır; her satırda `n_total = 50` | ✅ |
| Doğru ve geçersiz toplamları | puanlanmış dosyayla aynı | ✅ |
| Etiket dağılımı | 17 / 17 / 16 (her model, dil ve koşulda aynı) | ✅ |
| Taban çizgisi | 0,34 | ✅ |
| Eşlenik tablo | her satırda dört sayının toplamı 50 | ✅ |
| Grafik | `figures/fig1_dogruluk.png`; 2 panel, 12 çubuk, kesikli çizgi | ✅ |
| Testler, flake8, black | hatasız | ✅ 118 test |

## Ana sonuç tablosu

Doğruluk = doğru / 50; geçersiz cevaplar toplamda kalır ve yanlış sayılır.

| Model | Dil | Koşul | Doğru / toplam | Doğruluk | Geçersiz |
|---|---|---|---|---|---|
| Kumru-2B | TR | A | 16 / 50 | %32 | 3 |
| Kumru-2B | TR | B | 14 / 50 | %28 | 11 |
| Kumru-2B | TR | C | 15 / 50 | %30 | 3 |
| Kumru-2B | EN | A | 0 / 50 | %0 | 50 |
| Kumru-2B | EN | B | 0 / 50 | %0 | 50 |
| Kumru-2B | EN | C | 0 / 50 | %0 | 50 |
| Qwen-7B | TR | A | 33 / 50 | %66 | 0 |
| Qwen-7B | TR | B | 21 / 50 | %42 | 0 |
| Qwen-7B | TR | C | 17 / 50 | %34 | 0 |
| Qwen-7B | EN | A | 34 / 50 | %68 | 0 |
| Qwen-7B | EN | B | 30 / 50 | %60 | 0 |
| Qwen-7B | EN | C | 37 / 50 | %74 | 0 |

**Taban çizgisi:** en sık etiket (önce ya da sonra) 50 vakada 17 → 0,34. Rastgele tahmin 0,33.

## Eşlenik karşılaştırma

Aynı vaka iki koşulda: ikisinde de doğru, yalnız ilk koşulda doğru, yalnız ikinci koşulda doğru,
ikisinde de yanlış.

| Model | Dil | Çift | İkisinde doğru | Yalnız ilkinde | Yalnız ikincisinde | İkisinde yanlış |
|---|---|---|---|---|---|---|
| Kumru-2B | TR | A–B | 14 | 2 | 0 | 34 |
| Kumru-2B | TR | A–C | 14 | 2 | 1 | 33 |
| Kumru-2B | TR | B–C | 13 | 1 | 2 | 34 |
| Kumru-2B | EN | A–B | 0 | 0 | 0 | 50 |
| Kumru-2B | EN | A–C | 0 | 0 | 0 | 50 |
| Kumru-2B | EN | B–C | 0 | 0 | 0 | 50 |
| Qwen-7B | TR | A–B | 20 | 13 | 1 | 16 |
| Qwen-7B | TR | A–C | 16 | 17 | 1 | 16 |
| Qwen-7B | TR | B–C | 17 | 4 | 0 | 29 |
| Qwen-7B | EN | A–B | 24 | 10 | 6 | 10 |
| Qwen-7B | EN | A–C | 28 | 6 | 9 | 7 |
| Qwen-7B | EN | B–C | 24 | 6 | 13 | 7 |

## Ek tablo (betimleyici)

Kişi sayısına (3, 4, 5) ve doğru etikete göre doğruluk `notebooks/06_results.ipynb` Adım 6'da
"doğru / toplam" hücreleriyle gösteriliyor; ayrı dosyaya yazılmadı (Rehber'in çıktı listesinde yok).
Yeni bir deney değişkeni değildir; hata analizine (Aşama 10) ipucu olarak bırakıldı.

## Yorum

Bu aşamada sonuç yorumu yazılmadı (Rehber: "yalnızca tabloları ve grafiği üret"). Yorum hata
analiziyle (Aşama 10, Miray) ve final raporda (Aşama 12) yapılacak.

## Öteki değişiklik

`reports/asama-08.md` (Miray'in isteği, PR #10 incelemesi): "Üretim süresi" satırının adı
"Toplam süre (indirme ve yükleme dahil)" yapıldı; cevaplardaki `seconds` alanlarının toplamından
"Yalnızca üretim" satırı eklendi (Kumru 71,6 sn, Qwen-7B 89,3 sn).
