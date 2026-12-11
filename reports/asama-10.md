# Aşama 10 – Hata analizi

**Yazan:** Miray · **Dal:** `asama-10-hata-analizi` · **Notebook:** `notebooks/07_errors.ipynb`

## Ne yapıldı

- `src/errors.py`: Rehber'in dört fonksiyonu (`categorize`, `error_table`, `flip_table`,
  `pick_examples`) ve yardımcılar (`invalid_subtype`, `add_categories`, `answer_label_table`,
  `plot_errors`).
  Puanlama kodu (`src/scoring.py`) değişmedi; geçersiz alt türleri için yalnızca onun `normalize`,
  `label_pattern` ve `strip_answer_cue` fonksiyonları çağrılıyor.
- `tests/test_errors.py`: `categorize` için Rehber'in beş durumu Türkçe ve İngilizce etiketlerle
  (10 test), geçersiz alt türü kuralları (`kisa_etiketsiz` sınırı için ayrı test), elle yazılmış 2 vakalık `flip_table` örneği,
  `error_table`, `pick_examples` (tekrarlanabilirlik, az örnekli kategori), `answer_label_table`
  (iki dil, ters çevirme yönleri) ve grafik testleri.
  Gerçek veri okunmaz.
- 600 puanlanmış cevap (`data/scored/full_scored.jsonl`) yeniden puanlanmadan sınıflandı;
  `data/`, `config.yaml` ve öteki `src/` dosyaları değişmedi.
- `reports/errors.md`: kategori tablosu, değişen vaka sayıları ve her kategoriden seed 42 ile 3 örnek.
  Bu dosya `src/errors.py` fonksiyonlarıyla üretildi (notebook Adım 7'deki örneklerle aynı).
  Yorumlar ve H1–H4 değerlendirmesi Miray tarafından yazıldı (commit e31300a).

## Kategori kuralları

Her cevap tek bir kategoriye girer. Etiketler `config.yaml`'daki `labels` listelerinin sırasıyla
eşlenir (önce = before, sonra = after, belirlenemez = cannot be determined); İngilizce cevaplar
Türkçelerle aynı kurallarla sınıflanır.

| Kategori | Kural |
|---|---|
| `dogru` | `valid = true` ve `parsed = gold` |
| `ters_cevirme` | gold önce/sonra, `parsed` öteki (sonra/önce) |
| `tahmin_yurutme` | gold belirlenemez, `parsed` önce ya da sonra |
| `asiri_temkin` | gold önce/sonra, `parsed` belirlenemez |
| `gecersiz` | `valid = false` |

**Geçersiz alt türleri** (`invalid_subtype`). Ham cevap `normalize` ile küçük harfe çevrilir,
noktalama atılır, baştaki "Cevap:"/"Answer:" çıkarılır. Kurallar sırayla denenir, ilk tutan
alt türü verir:

1. `bos`: geriye hiçbir şey kalmıyor.
2. `iki_etiket`: cevabın kendi dilindeki etiketlerden en az ikisi tam kelime olarak geçiyor
   (ör. soruyu tekrar eden "Did X arrive before or after Y?").
3. `yanlis_dil`: kendi dilinin etiketi yok, öteki dilin etiketi tam kelime olarak geçiyor
   (ör. Türkçe metne "after").
4. `kisa_etiketsiz`: hiçbir etiket yok ve cevap en çok 3 kelime (ör. "E", "Burcu"). Sınır kodda
   `SHORT_MAX_WORDS = 3`; kelimeler noktalama ve cevap satırı atıldıktan sonra sayılır.
5. `aciklama_uzun`: geri kalan her şey; etiketin yanında başka kelimeler (ör. "Ali, Deniz'den önce
   geldi.") ya da etiketsiz, 3 kelimeden uzun cevap (ipucu ya da soru tekrarı, cümle).

Geçersiz alt türlerinin sayıları (167 geçersiz cevabın hepsi Kumru'nun):

| Model | Dil | Koşul | `bos` | `iki_etiket` | `yanlis_dil` | `kisa_etiketsiz` | `aciklama_uzun` | Toplam |
|---|---|---|---|---|---|---|---|---|
| Kumru-2B | TR | A | 0 | 0 | 0 | 0 | 3 | 3 |
| Kumru-2B | TR | B | 0 | 0 | 0 | 5 | 6 | 11 |
| Kumru-2B | TR | C | 0 | 0 | 0 | 1 | 2 | 3 |
| Kumru-2B | EN | A | 0 | 5 | 0 | 0 | 45 | 50 |
| Kumru-2B | EN | B | 0 | 10 | 0 | 0 | 40 | 50 |
| Kumru-2B | EN | C | 0 | 0 | 0 | 0 | 50 | 50 |
| **Toplam** | | | **0** | **15** | **0** | **6** | **146** | **167** |

**Değişim türü** (`flip_table`). Her (vaka, model, dil) için A, B, C'de doğru (D) / yanlış (Y)
deseni (ör. `DYY`); `degisim`: `hep_dogru` (DDD), `hep_yanlis` (YYY) ya da `degisen`.

## Çıktılar

| Çıktı | İçerik |
|---|---|
| `reports/errors.csv` | 383 satır, her yanlış cevap: `prompt_id, model, lang, condition, gold, parsed, kategori, gecersiz_alt_turu` |
| `reports/flips.csv` | 200 satır (50 vaka × 2 model × 2 dil): `case_id, model, lang, A, B, C, kategori_A, kategori_B, kategori_C, desen, degisim` |
| `figures/fig2_hatalar.png` | 2 panel (Kumru, Qwen-7B); her panelde 6 yığılı çubuk (TR-A … EN-C), yığının boyu = yanlış sayısı |
| `reports/answer_labels.csv` | 12 satır, model × dil × koşul: `once, sonra, belirlenemez, gecersiz, ters_sonra_once, ters_once_sonra` (modelin yazdığı etiketler ve ters çevirmenin yönü) |
| `reports/errors.md` | Kategori tablosu, değişen vakalar, yazılan etiketlerin dağılımı, örnekler, yorumlar |

CSV dosyaları UTF-8 (BOM'lu) ve LF satır sonuyla yazıldı (`src/analysis.py` → `write_csv`).
Grafikte dört kategori sabit sırayla dört ayrı renk; palet renk körlüğü denetiminden geçti, sayılar
dilimlerin içinde ve çubukların üstünde yazılı.

## Kontroller

| Kontrol | Beklenen | Sonuç |
|---|---|---|
| Kategori toplamı | her model × dil × koşulda hata kategorileri = 50 − `n_correct` (`results.csv`) | ✅ 12/12 |
| Geçersiz sayısı | her grupta `gecersiz` = `n_invalid` (`results.csv`) | ✅ 12/12 |
| Doğru sayısı | `dogru` = `n_correct` | ✅ 12/12 |
| `flips.csv` | 200 satır, (vaka, model, dil) tekrarsız | ✅ |
| A–C ve A–B değişimleri | `reports/paired.csv` ile aynı | ✅ |
| `errors.csv` | 383 satır = 600 − 217 doğru; 167 geçersiz = `n_invalid` toplamı | ✅ |
| Örnekler | aynı seed ile ikinci seçim aynı | ✅ |
| Yazılan etiket tablosu | her satırda etiket sütunlarının toplamı 50; iki yönün toplamı = `ters_cevirme`; geçersiz = `gecersiz`; `answer_labels.csv` bellekteki tabloyla aynı | ✅ 12/12 |
| CSV biçimi | UTF-8 BOM, LF | ✅ |
| Testler, flake8, black | hatasız | ✅ 149 test (31 yeni) |

### Ters çevirme kontrolleri

(a) Ters çevirme C'de B'den fazla mı? (b) C − B farkı Türkçede İngilizceden büyük mü?

| Model | Dil | A | B | C | C − B | (a) C > B |
|---|---|---|---|---|---|---|
| Kumru-2B | TR | 17 | 14 | 17 | 3 | evet |
| Kumru-2B | EN | 0 | 0 | 0 | 0 | hayır |
| Qwen-7B | TR | 4 | 15 | 16 | 1 | evet |
| Qwen-7B | EN | 6 | 2 | 3 | 1 | evet |

| Model | TR (C − B) | EN (C − B) | (b) TR > EN |
|---|---|---|---|
| Kumru-2B | 3 | 0 | evet |
| Qwen-7B | 1 | 1 | hayır |

Kumru'nun İngilizce cevaplarının hepsi geçersiz olduğu için Kumru EN'de ters çevirme tanım gereği 0;
Kumru'nun (b) sonucu bu yüzden karşılaştırma değildir. Farklar 1–3 vakadır.

## Sorunlar

- Bu veride `bos` ve `yanlis_dil` alt türlerine giren cevap yok. İki kural yine de kodda ve
  testlerde var.

## Yorum

Yorumlar `reports/errors.md`'de (hata kategorilerinin altında ve Hipotezler bölümünde).

## Öteki değişiklik

PR #12 incelemesi (Aleyna) üzerine eklendi: `answer_label_table` ve `reports/answer_labels.csv`
(modelin yazdığı etiketlerin dağılımı ve ters çevirmenin yönü), notebook Adım 8 ve `errors.md`'deki
yeni tablo. Ters çevirme, tahmin yürütme ve H1–H3 yorumlarına "önce" etiketine çökme notu eklendi;
H1 ve H2 kararları değişmedi. Notebook'ta Kaydetme hücresi Kontrol'ün önüne alındı, böylece kontrol
kaydedilen CSV'leri de okuyor.
