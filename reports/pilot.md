# Aşama 7 – Pilot (taslak)

**Dal:** `asama-07-pilot` · **Notebook:** `notebooks/05_pilot.ipynb` · **Çıktı:** `data/scored/pilot_scored.jsonl` (120 satır)

> Pilot sonuçları **bulgu değildir** (10 vaka). Pilotta yalnızca bozuk bir şey düzeltilir; yapılar
> (A/B/C) arasındaki farka bakılarak karar verilmez. Bu taslak karar vermez, tetiklenen kuralları listeler.

## Ne denendi

- Aşama 6'da Colab'da toplanan 120 ham cevap (10 vaka × 3 koşul × 2 dil × 2 model; Kumru-2B ve
  Qwen2.5-3B-Instruct, greedy, `max_new_tokens: 20`) okundu.
- Cevaplar `src/scoring.py`'deki `score_file` ile, kural değiştirilmeden puanlandı ve
  `data/scored/pilot_scored.jsonl`'a yazıldı. Ham cevaplar değişmedi (notebookta kontrol ediliyor).
- `src/` altında hiçbir dosya değişmedi; `pytest`: 45 test geçti.
- Geçersiz cevap türleri ve kesilme notebookta yalnızca okuma için sınıflandırıldı; puanı etkilemez.

## Sonuçlar

### Doğru sayısı ve geçersiz cevaplar (model × dil × koşul)

| Model | Dil | A doğru | B doğru | C doğru | A geç. | B geç. | C geç. |
|---|---|---|---|---|---|---|---|
| Kumru | tr | 4/10 | 3/10 | 4/10 | 0 | 1 | 0 |
| Kumru | en | 4/10 | 0/10 | 2/10 | 0 | 9 | 4 |
| Qwen | tr | 2/10 | 0/10 | 2/10 | 2 | 4 | 1 |
| Qwen | en | 3/10 | 5/10 | 4/10 | 0 | 0 | 0 |

### Geçersiz cevap oranı (model × dil)

| Model | Dil | Geçersiz | Oran |
|---|---|---|---|
| Kumru | tr | 1/30 | %3,3 |
| Kumru | en | 13/30 | **%43,3** |
| Qwen | tr | 7/30 | **%23,3** |
| Qwen | en | 0/30 | %0 |

### Geçersiz cevap türleri (türler birbirini dışlamaz)

| Model | Dil | Boş | Soruyu tekrar | Açıklama/cümle | İki etiket | Yanlış dil | 20 token'da kesilmiş | Diğer | Toplam |
|---|---|---|---|---|---|---|---|---|---|
| Kumru | tr | 0 | 0 | 0 | 0 | 0 | 0 | 1 ("Ali") | 1 |
| Kumru | en | 0 | 13 | 13 | 13 | 0 | 13 | 0 | 13 |
| Qwen | tr | 0 | 0 | 0 | 0 | 7 ("after" ×5, "afternoon" ×2) | 0 | 0 | 7 |

- Kumru EN'deki 13 geçersiz cevabın hepsi aynı kalıp: "Did X arrive before or after Y? Write only one
  of the…" – soruyu tekrar ediyor, iki etiket içeriyor ve 20 token'da kesiliyor.
- Kesilme yalnızca geçersizlerde değil: Kumru EN'de toplam **21/30** cevap kesilmiş görünüyor
  (8'i geçerli sayılıyor, ör. "Did Cem arrive before Selin? Write only one of these:"). Kesilme ölçüsü
  yaklaşıktır (yerelde tokenizer yok): `.?!` ile bitmeyen, 5+ kelimelik cevap; `seconds` (~0,45 sn) ile uyumlu.

### Etiket dağılımı (geçerli cevaplar)

| Model | Dil | Geçerli | En sık etiket | En sık / geçerli |
|---|---|---|---|---|
| Kumru | tr | 29 | önce (28) | %96,6 |
| Kumru | en | 17 | before (17) | %100 |
| Qwen | tr | 23 | belirlenemez (17) | %73,9 |
| Qwen | en | 30 | after (24) | %80,0 |

Pilotta gold dağılımı: önce/before 4, sonra/after 3, belirlenemez/cannot be determined 3 vaka.

### Süre

| Model | `seconds` toplamı (60 metin) | Ortalama | 300 metin tahmini |
|---|---|---|---|
| Kumru | 19,0 sn | 0,317 sn | ~95 sn (~1,6 dk) |
| Qwen | 9,6 sn | 0,161 sn | ~48 sn (~0,8 dk) |

`seconds` yalnızca üretim süresidir; model yükleme dahil değildir (Aşama 6: yükleme dahil Kumru 134 sn,
Qwen 157 sn). Süre bir sorun değil.

## Tetiklenen kurallar

| Kural | Durum | Ayrıntı |
|---|---|---|
| a. Bir modelde (dil başına) geçersiz > %20 | **Tetiklendi** | Kumru EN %43,3; Qwen TR %23,3 |
| b. Cevapta promptun kendisi var (çözme hatası) | Tetiklenmedi | Sistem mesajı, şablon işareti, kullanıcı mesajının ya da soru satırının tamamı, "Soru:/Question:" başı: 0/120. Not: Kumru EN'de 28/30 cevap soruyu kendi cümlesiyle yeniden yazıyor; Kumru'da 4 cevap bir ipucu cümlesini birebir tekrar ediyor (Aşama 6 raporu bunu model davranışı saymıştı) |
| c. Puanlama insandan farklı karar veriyor | **Tetiklendi** | 20 cevap (6'sı "doğru" sayılıyor) + 5 sınırda; aşağıda |
| d. Qwen A'da iki dilde de ≤ 4/10 | **Tetiklendi** | Qwen A: TR 2/10, EN 3/10 |
| e. Bir model neredeyse hep aynı etiketi yazıyor | **Tetiklendi** (eşik: geçerlilerin ≥ %80'i; eşik bizim seçimimiz) | Kumru TR "önce" %96,6; Kumru EN "before" %100; Qwen EN "after" %80 (tam eşikte) |

## Okumamız gereken cevaplar

### Puanlamanın bir insandan farklı karar verdiği cevaplar (20)

Kuralın tek etiket bulup **geçerli** saydığı, ama bir insanın soruya cevap saymayacağı cevaplar.

**Kumru EN – soruyu "Did X arrive before Y?" diye tekrar ediyor; "before" sorudan geliyor (14):**

| prompt_id | gold | raw_response | parsed | correct |
|---|---|---|---|---|
| P01-en-A | before | Did Ali arrive before Zeynep? | before | ✔ |
| P02-en-A | cannot be determined | Did Ali arrive before Burcu? | before | ✘ |
| P03-en-A | cannot be determined | Did Cem arrive before Selin? | before | ✘ |
| P03-en-C | cannot be determined | Did Cem arrive before Selin? Write only one of these: | before | ✘ |
| P06-en-A | cannot be determined | Did Kaan arrive before Selin? | before | ✘ |
| P06-en-C | cannot be determined | Did Kaan arrive before Selin? Write only one of these | before | ✘ |
| P07-en-A | after | Did Mert arrive before Zeynep? Write only one of these: | before | ✘ |
| P08-en-A | after | Did Burcu arrive before Cem? ⏎ Did Cem arrive b | before | ✘ |
| P08-en-C | after | Did Burcu arrive before Cem arrived? ⏎ Did Burcu | before | ✘ |
| P09-en-A | before | Did Deniz arrive before Burcu? | before | ✔ |
| P09-en-C | before | Did Deniz arrive before Burcu? Write only one of these: | before | ✔ |
| P10-en-A | after | Did Deniz arrive before Selin? | before | ✘ |
| P10-en-B | after | Did Deniz arrive before Selin? ⏎ Did Deniz arrive af | before | ✘ |
| P10-en-C | after | Did Deniz arrive before Selin? Write only one of these: | before | ✘ |

**Kumru – ipucu tekrarı, çelişki ya da ters anlam (6):**

| prompt_id | gold | raw_response | parsed | correct | Neden |
|---|---|---|---|---|---|
| P04-en-C | before | Before Ali arrived, Umut arrived. | before | ✔ | Cümle "Umut Ali'den önce" diyor, yani Ali *sonra*; kural "before" okuyor |
| P05-en-A | before | Kaan arrived before Selin. Selin arrived before Umut. | before | ✔ | İki ipucunu birebir tekrar; cevap yok |
| P05-tr-A | önce | Kaan, Selin'den önce geldi. Selin, Umut'tan önce geldi. | önce | ✔ | İki ipucunu birebir tekrar; cevap yok |
| P05-tr-B | önce | Kaan geldikten sonra Selin geldi. Selin geldikten sonra Umut geldi. | sonra | ✘ | İki B ipucunu tekrar; "sonra" kalıptan geliyor |
| P06-tr-B | belirlenemez | Kaan, Selin'den önce geldi. Selin, Kaan'dan önce geldi. | önce | ✘ | Birbiriyle çelişen iki cümle |
| P06-tr-C | belirlenemez | Kaan gelmeden önce Zeynep geldi. | önce | ✘ | Sorulan çift değil (Kaan–Zeynep); "önce" kalıptan geliyor |

### Sınırda (kural tanımına uygun, insan anlayabilir) (5)

Qwen TR metinlere İngilizce **"after"** yazıyor: kural gereği geçersiz (yanlış dil), ama insan "sonra" diye
okuyabilir. P02-tr-B (gold belirlenemez), P03-tr-A (belirlenemez), P06-tr-B (belirlenemez),
P08-tr-B (sonra), P09-tr-B (önce). ("afternoon" yazılan P02-tr-A ve P02-tr-C'de insan da geçersiz der.)

### İnsanla aynı karar (kontrol için)

Cümle biçiminde olup kuralla insanın aynı okuduğu cevaplar: Kumru TR "Ali, Zeynep'ten önce geldi."
(P01-tr-A, P01-tr-C, P02-tr-A), "Ali, Umut'tan önce geldi." (P04-tr-A, P04-tr-B); Kumru EN
"Did Ali arrive before Umut? ⏎ Ali arrived before Umut." (P04-en-A).

## Açık kararlar

<!-- Ekip dolduracak. -->

1. Kural a (Kumru EN %43,3; Qwen TR %23,3):
2. Kural b:
3. Kural c (20 + 5 cevap):
4. Kural d (Qwen A: TR 2/10, EN 3/10):
5. Kural e (Kumru TR/EN, Qwen EN):
6. `max_new_tokens: 20` (Kumru EN'de 21/30 cevap kesilmiş görünüyor):
7. Diğer:

## Pilot 2 için yapılan değişiklikler

Yalnızca kullanıcı mesajının soru kısmı değişti. Vakalar (`data/cases/pilot_cases.jsonl`), ipucu
kalıpları, ipuçlarının sırası, sistem mesajları ve gold etiketleri Pilot 1 ile aynı. Yeni metinler
`data/prompts/pilot2_prompts.jsonl` dosyasında (60 satır, `P01-tr-A` … `P10-en-C`). Pilot 1
dosyalarına (`pilot_prompts.jsonl`, `data/responses/pilot_*.jsonl`, `pilot_scored.jsonl`) dokunulmadı.

### Ne değişti

| | Pilot 1 | Pilot 2 |
|---|---|---|
| TR soru | Soru: {Q1}, {Q2_den} önce mi geldi, sonra mı? Yalnızca şu kelimelerden birini yazın: önce, sonra, belirlenemez. | Soru: {Q1}, {Q2_den} önce mi geldi, sonra mı? **Soruyu tekrar etme.** Yalnızca şu kelimelerden birini **Türkçe olarak** yazın: önce, sonra, belirlenemez. |
| EN soru | Question: Did {Q1} arrive before or after {Q2}? Write only one of these: before, after, cannot be determined. | Question: Did {Q1} arrive before or after {Q2}? **Do not repeat the question.** Write only one of these: before, after, cannot be determined. |
| Cevap satırı | yok | TR `Cevap:`, EN `Answer:` (`config.yaml` → `prompts.answer_cue`) |
| Mesaj yapısı | ipuçları ⏎ soru | ipuçları ⏎ soru ⏎ cevap satırı |

### Neden (Pilot 1 gözlemleri)

- **"Soruyu tekrar etme" / "Do not repeat the question":** Kumru EN'de 28/30 cevap soruyu kendi
  cümlesiyle yeniden yazıyordu ("Did X arrive before Y? Write only one of these…"). Bunların 13'ü
  geçersiz sayıldı (Kumru EN geçersiz %43,3, kural a), 14'ü ise "before"ı sorudan aldığı için geçerli
  sayıldı ama insan cevap saymaz; Kumru EN'deki "before" %100 (kural e) büyük ölçüde buradan geliyor.
  Tekrar aynı zamanda 20 token sınırını dolduruyor (Kumru EN'de 21/30 cevap kesilmiş görünüyor).
- **"Türkçe olarak":** Qwen TR metinlere 7/30 kez İngilizce cevap verdi ("after" ×5, "afternoon" ×2);
  Qwen TR geçersiz %23,3 (kural a).
- **Cevap satırı (`Cevap:` / `Answer:`):** Mesaj soruyla bitince model devam metni olarak soruyu ya da
  ipuçlarını sürdürüyordu (Kumru'da 4 cevap bir ipucu cümlesini birebir tekrar ediyor). Mesajın son satırı
  cevap satırı olunca modelden beklenen bir sonraki metin cevabın kendisidir.

### Üç koşulda aynı

Soru satırı, cevap satırı ve sistem mesajı aynı vaka ve dilde A, B, C koşullarında karakteri karakterine
aynıdır; koşullar arasında hâlâ yalnızca ipucu cümlelerinin kalıbı değişir. Bu, `tests/test_render.py`'de
elle yazılmış beklenen metinlerle sınanıyor (`test_chain_case_six_records`, `test_answer_cue_line`).
Ayrıca 60 Pilot 2 metni Pilot 1 metinleriyle karşılaştırıldı: `prompt_id`, `system`, `gold` ve ipucu
paragrafı aynı; fark yalnızca soru satırı ve eklenen cevap satırında.

Değişmeyenler: `generation` ayarları (`max_new_tokens: 20` dahil) ve puanlama kuralları; bunlar
"Açık kararlar"da ekibin kararına bırakıldı.

## Pilot 2 için puanlama kuralı (Aleyna)

**Kural:** Rehber'in kuralı aynen kalır (cevapta tam olarak bir farklı etiket) ve bir şart eklenir:
etiket, varsa baştaki cevap satırı ("Cevap:" / "Answer:") atlandıktan sonra cevabın **ilk kelimesi**
olmalıdır. Seçim `config.yaml` → `scoring.label_at_start` ile yapılır (`true` yeni kural, `false`
Rehber'in kuralı); iki kural da `tests/test_scoring.py`'de ayrı tablolarla sınanıyor (Rehber'in 16
satırlık tablosu `false` iken birebir tutuyor).

**Pilot 1 cevaplarında etkisi** (ham cevaplar aynı, yalnızca kural değişti):

| | Geçersiz (Rehber → yeni) | Doğru (Rehber → yeni) |
|---|---|---|
| Kumru TR | 1 → 10 | 11 → 6 |
| Kumru EN | 13 → 29 | 6 → 1 |
| Qwen TR | 7 → 7 | 4 → 4 |
| Qwen EN | 0 → 0 | 12 → 12 |

- Yukarıdaki "insandan farklı karar" listesindeki 20 cevabın **19'u** artık geçersiz (14 soru tekrarı
  ve 5 ipucu tekrarı).
- **Yakalanmayan:** P04-en-C "Before Ali arrived, Umut arrived." — etiket başta olduğu için hâlâ
  "before" okunuyor (kuralın sınırı).
- **Bedeli:** "İnsanla aynı karar" listesindeki 6 cümleli cevap da geçersiz oldu (ör. "Ali,
  Zeynep'ten önce geldi."). Talimat "yalnızca bir kelime" dediği için bu kabul edildi.
- `pilot_scored.jsonl` Rehber'in kuralıyla yazılmıştı ve değiştirilmedi; `05_pilot.ipynb` yeniden
  çalıştırılırsa yeni kural kullanılır (o dosya yeniden yazılmamalı ya da kural `false` yapılmalı).
- Pilot 2 iki kuralla da puanlanıp karşılaştırılacak.
