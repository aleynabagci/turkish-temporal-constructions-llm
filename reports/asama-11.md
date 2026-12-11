# Aşama 11 – İyileştirme çalışması

**Yazan:** Miray · **Dal:** `asama-11-iyilestirme` · **Notebook:** `notebooks/08_improvement.ipynb`

## Neden

Hata analizinde (Aşama 10, `reports/errors.md`) Qwen-7B'nin Türkçe B ve C koşullarındaki doğruluk
düşüşünün büyük kısmı ters çevirmeden geliyordu ve bu ters çevirmelerin hepsi aynı yöndeydi:
doğru cevap "sonra" iken model "önce" yazmış. Qwen Türkçede A'da 50 cevabın 27'sinde "önce"
yazarken B'de 46'sında, C'de 48'inde yazıyor (`reports/answer_labels.csv`). Bu, yapıyı ters
okumaktan çok iki zarf-fiil yapısında (-dikten sonra, -meden önce) "önce" etiketine çökmeye
benziyor. Ana deneyde model yalnızca tek kelime yazıyordu.

Bu çalışmada aynı metinlerde modelden önce kişilerin geliş sırasını, son satıra cevabı yazması
istenir. Soru: model sırayı açıkça yazınca etikete çökme azalıyor mu ve doğruluk değişiyor mu?

## Ne yapıldı

- Ana deneyin 300 metni (`data/prompts/full_prompts.jsonl`) **yalnızca talimat değiştirilerek**
  yeniden üretildi: `data/prompts/improve_prompts.jsonl`. İpucu cümleleri, soru cümlesi
  ("Soru: X, Y'den önce mi geldi, sonra mı?" / "Question: Did X arrive before or after Y?") ve
  cevap satırı ("Cevap:"/"Answer:") birebir aynı; soru satırında soru cümlesinden sonraki talimat
  ve sistem mesajı değişti. Kimlikler `V001-tr-A-imp` biçiminde; `case_id`, `lang`, `condition`,
  `gold` aynı.
- `src/improvement.py`:
  - `make_improve_prompts(prompts, cfg)`: yeni metinleri üretir. Soru satırını ilk "?" işaretinden
    ikiye ayırır ve değiştirdiği kısmın gerçekten ana deneyin talimatı olduğunu denetler.
  - `last_line(text)`: son boş olmayan satır.
  - `score_improve(responses, cfg)`: her cevabın `last_line`'ına ana deneyin kuralı
    (`src/scoring.py` → `score`, `only_label`) uygulanır. Puanlama kodu değişmedi.
  - `compare(old_scored, new_scored)`: model × dil × koşul için eski doğru, yeni doğru, fark ve
    eşleşik dört sayı (ikisinde doğru, yalnız eskide, yalnız yenide, ikisinde yanlış). Her yeni
    cevap aynı model ve aynı metindeki eski cevapla eşleşir.
  - `label_distribution(scored, cfg)`: yeni cevaplarda yazılan etiketler (once, sonra,
    belirlenemez, gecersiz); `src/errors.py` → `answer_label_table`'ı kullanır.
- `tests/test_improvement.py`: `last_line`, `make_improve_prompts` (TR ve EN: ipucu ve soru
  cümleleri değişmiyor, yalnızca talimat değişiyor), `score_improve`, `compare` (elle yazılmış
  örnekte eşleşik sayılar), `label_distribution`. Gerçek veri okunmaz.
- `notebooks/08_improvement.ipynb`: metin üretimi ve kontrolü çalıştırıldı. Puanlama, karşılaştırma
  ve etiket dağılımı hücreleri hazır; cevap dosyaları yokken atlanıyor.
- `notebooks/04_run_models_colab.ipynb`: ayar hücresine `IMPROVE` seçeneği eklendi (varsayılan
  `False`, ana deneyle aynı). `True` olunca `RUN = PROMPTS = "improve"` ve `BRANCH =
  "asama-11-iyilestirme"`; Adım 2 hücresinde `max_new_tokens` `improvement`'tan alınır ve
  metinlerdeki sistem mesajının `improvement.system` ile aynı olduğu denetlenir.
  `src/run_models.py` değişmedi.
- Ana deneyin hiçbir dosyası (`full_*`, dondurulmuş `config.yaml` bölümleri) değişmedi.

## Ayarlar (`config.yaml` → `improvement`)

| Ayar | Ana deney | İyileştirme |
|---|---|---|
| Metinler | `full_prompts.jsonl` | `improve_prompts.jsonl` (aynı 300 metin) |
| Talimat (TR) | "Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez." | "Önce kişilerin geliş sırasını yaz; sırası bilinmeyenleri belirt. Son satıra yalnızca cevabı Türkçe olarak yaz: önce, sonra ya da belirlenemez." |
| Talimat (EN) | "Do not repeat the question. Write only one of these: before, after, cannot be determined." | "First write the order in which the people arrived; mark those whose order is unknown. On the last line, write only the answer: before, after, or cannot be determined." |
| Sistem (TR) | "Sen mantık sorularını yanıtlayan bir asistansın. Yalnızca istenen kelimeyi yaz." | "Sen mantık sorularını yanıtlayan bir asistansın." |
| Sistem (EN) | "You are an assistant that answers logic questions. Write only the requested word." | "You are an assistant that answers logic questions." |
| `max_new_tokens` | 20 | 150 |
| Öteki üretim ayarları | greedy (`do_sample: false`), `repetition_penalty: 1.0`, float16, Qwen 4-bit | aynı |
| Modeller ve revision | `kumru`, `qwen7b` | aynı |
| Puanlama | `only_label`, cevabın tamamına | `only_label`, cevabın son boş olmayan satırına |
| Cevap dosyaları | `full_{model}.jsonl` | `improve_{model}.jsonl` |

**Sistem mesajı değişikliği.** Ana deneydeki "Yalnızca istenen kelimeyi yaz." / "Write only the
requested word." cümlesi çıkarıldı: modelden önce sırayı yazmasını isteyen yeni talimatla
çelişiyor. Sistem mesajının geri kalanı aynı. Bu yüzden iki çalıştırma arasında iki şey birlikte
değişiyor (talimat ve sistem mesajındaki bu cümle); fark ikisinin toplam etkisidir.

**TR talimatında "Türkçe olarak".** Pilot 1'de Qwen Türkçe metinlere İngilizce cevap verdi; bu
yüzden Pilot 2'den beri ana deneyin TR talimatında "Türkçe olarak" var (`config.yaml` →
`prompts.question`). Yeni TR talimatında da "Son satıra yalnızca cevabı Türkçe olarak yaz" denir:
pilotta görülen sorun yeniden ortaya çıkmasın ve ana deneyle bu açıdan fark olmasın. İngilizce
talimatta karşılığı yok (ana deneyde de yoktu).

**`max_new_tokens`.** Sıra ve cevap satırı 20 token'a sığmaz; 150 verildi. Cevap 150 token'da
kesilirse son satır cevap satırı olmayabilir ve cevap geçersiz sayılır.

## Kontroller (metin üretimi)

| Kontrol | Sonuç |
|---|---|
| 300 metin, kimlikler tekrarsız, sıra `full_prompts.jsonl` ile aynı | ✅ |
| Her dil × koşulda 50 metin | ✅ |
| İpucu cümleleri, soru cümlesi ve cevap satırı `full_prompts.jsonl` ile birebir aynı | ✅ 300/300 |
| Talimat ve sistem mesajı `config.yaml` → `improvement` ile aynı | ✅ 300/300 |
| `case_id`, `lang`, `condition`, `gold` aynı; alan kümesi aynı | ✅ |
| Notebook 04: `IMPROVE = False` iken ayarlar ana deneyle aynı (`full`, `max_new_tokens` 20) | ✅ (yerelde ayar hücreleri denendi) |
| Testler, flake8, black | ✅ |

## Colab çalıştırması

`notebooks/04_run_models_colab.ipynb`, `IMPROVE = True` ile `asama-11-iyilestirme` dalından
çalıştırıldı (11 Aralık 2026). Çıktılı kopya: `notebooks/04_run_models_colab_improve.ipynb`; asıl
notebook 04 değişmedi.

| | Kumru-2B | Qwen-7B (4-bit) |
|---|---|---|
| GPU | Tesla T4 | Tesla T4 |
| Cevap | 300 | 300 |
| Üretim süresi (`seconds` toplamı) | 75,3 sn | 1206,4 sn (~20,1 dk) |
| Metin başına ortalama / en uzun | 0,25 / 1,37 sn | 4,02 / 8,29 sn |
| Model yükleme dahil (notebook'taki süre) | 129 sn | 1387 sn |
| Çalıştırma zamanı (UTC) | 20:56:45 – 20:57:59 | 21:01:04 – 21:21:06 |

Üretim ayarları (Colab çıktısı): `max_new_tokens: 150`, `do_sample: False`,
`repetition_penalty: 1.0`, `dtype: float16`. Kütüphaneler `requirements-colab.txt` ile aynı
(torch 2.14.1+cu130, transformers 5.24.1, accelerate 1.16.0, huggingface_hub 1.33.0,
bitsandbytes 0.50.2); Python 3.13.18 (dosyada 3.13.16 yazıyor; Colab Python'u güncellemiş,
kütüphane sürümleri aynı). Qwen'in metin başına süresi ana deneyin yaklaşık 4–5 katı: cevaplar
artık sıra ve gerekçe içeriyor.

### Kontroller (cevaplar)

Kontroller `notebooks/08_improvement.ipynb` Adım 4'te ve Kontrol bölümünde kodla yapılıyor.

| Kontrol | Sonuç |
|---|---|
| Her modelde 300 satır | ✅ 300 + 300 |
| `prompt_id` sırası `improve_prompts.jsonl` ile aynı | ✅ iki model |
| `user` ve `system` alanları `improve_prompts.jsonl` ile birebir aynı | ✅ 600/600 |
| `model_name` ve `revision` `config.yaml` ile aynı | ✅ iki model |
| Boş cevap | ✅ 0 |
| Colab kopyasında `IMPROVE = True` (ayar hücresi) ve `'max_new_tokens': 150` (Adım 2 çıktısı) | ✅ |
| Colab: Hugging Face'teki güncel revision `config.yaml` ile aynı | ✅ iki model |
| Colab: belirlenimcilik (ilk 5 metin ikinci kez) | ✅ değişen yok |
| Colab: istem cevaba sızmıyor (soru satırı hiçbir cevapta geçmiyor) | ✅ |

### Puanlama ve çıktılar

- `data/scored/improve_scored.jsonl` (600 satır): her cevaba `last_line`, `parsed`, `valid`,
  `correct` eklendi; ham cevap değişmedi.
- `reports/improvement.csv` (12 satır): model × dil × koşul için `n, old_correct, new_correct,
  diff, both_correct, only_old, only_new, both_wrong`. `old_correct` `reports/results.csv`'deki
  `n_correct` ile aynı (12/12).
- `reports/improvement_labels.csv` (12 satır): `once, sonra, belirlenemez, gecersiz, n_valid,
  n_correct, valid_accuracy` (doğru / geçerli; geçerli cevabı olmayan grupta boş).
- CSV'ler UTF-8 (BOM'lu) ve LF.
- Geçersiz cevapların alt türleri (`src/improvement.py` → `invalid_subtype`, `invalid_table`;
  notebook Adım 7): `kesilmis`, `tekrar`, `cumle`, `diger`. Kurallar sırayla denenir:
  1. `kesilmis`: ham cevap en az 400 karakter ve `.`, `!`, `?` ile bitmiyor.
  2. `tekrar`: son satırda bir ipucu cümlesi, soru cümlesi ya da talimattaki etiket listesi
     ("önce, sonra ya da belirlenemez") geçiyor.
  3. `cumle`: son satır en az 3 kelime.
  4. `diger`: geri kalan her şey.

  **`kesilmis` yaklaşık bir kuraldır.** Token sayısı yerelde ölçülemiyor: Qwen ve Kumru
  tokenizer'ları yalnızca Colab'da yükleniyor (Kural A-9). Kural, cevabın cümle ortasında
  bitmesine ve uzunluğuna bakıyor. 150 token İngilizcede yaklaşık 450–650 karakter; bu
  çalıştırmada kesilmiş görünen en kısa cevap 461 karakter. İki sınırlılık var:
  - Sınırda tesadüfen noktayla biten cevaplar bu türe girmiyor. Qwen EN'de en az 3 cevap
    (V008-en-C, V036-en-A, V040-en-A) 7 saniyeden uzun sürüp noktayla bitiyor; büyük olasılıkla
    kesilmişler ama `tekrar` ya da `cumle` sayılıyorlar.
  - Türkçe metin token başına daha az karakter tutuyor; Türkçede kesilen bir cevap 400
    karakterden kısa kalabilir. Bu çalıştırmada 400 karakterden uzun geçersiz Türkçe cevap yok.

## Sıradaki adımlar

1. ~~Colab'da `IMPROVE = True` ile çalıştırma~~ (yapıldı, yukarıda).
2. ~~`notebooks/08_improvement.ipynb`: puanlama, karşılaştırma, etiket dağılımı~~ (yapıldı).
3. Sonuçlar ve yorum `reports/improvement.md`'ye yazılır.
