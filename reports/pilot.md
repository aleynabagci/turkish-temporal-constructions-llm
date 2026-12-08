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

### Kararlar (Pilot 1–3'ten sonra, ekip)

Gerekçelerin hiçbiri yapılar (A/B/C) arasındaki farka dayanmıyor. Yalnızca geçersiz cevap oranı, kullanılan
etiketler, A koşulundaki (temel çizgi) doğru sayısı ve cevapların değişip değişmediği kullanıldı. Pilot sonuçları
bulgu değildir.

1. **Çok dilli model: `Qwen/Qwen2.5-7B-Instruct`, 4-bit (NF4).** Gerekçe kural d: Qwen2.5-3B A koşulunda iki
   dilde de ≤ 4/10 doğru yaptı (Pilot 1 ve 2: TR 2/10, EN 3/10). Qwen-7B Pilot 2'de A'da TR 7/10, EN 8/10 doğru
   yaptı. `only_label` kuralıyla yeniden puanlandığında da (Pilot 3) iki dilde geçersiz cevabı 0/30, üç etiketi
   de kullanıyor; Pilot 3 ölçütlerinin üçünü de geçiyor.
2. **Türkçe model: `vngrs/Kumru-2B` kalıyor, float16.** Gerekçe Pilot 3'ün karar kuralı ("ikisi de geçemezse
   Kumru kalır"): Kumru float32 ve Turkcell-LLM-7b-v1 (4-bit) ölçütlerin hiçbirini hiçbir dilde geçmedi.
   Turkcell'in geçersiz oranı TR'de 30/30, EN'de 27/30 (EN'deki geçersizlerin hepsi Türkçe yazılmış).
   float32, Kumru'nun 60 cevabının hiçbirini değiştirmedi (Pilot 2 float16 ile karakteri karakterine aynı) ve
   metin başına üretimi yaklaşık iki kat yavaşlattı (0,25 → 0,54 sn). Bu yüzden Pilot 1 ve 2'deki gibi float16
   kullanılır. Kumru'nun biçim talimatına uymaması **bulgu olarak raporlanacak**: TR'de geçersiz oranı %23,3 ve
   geçerli cevapların hepsi "önce" (23/23). EN'de 30 cevabın 30'u geçersiz (soru/ipucu tekrarı ya da cümle). Bu
   yüzden Kumru'nun yapılar arasındaki farkı ölçülemeyebilir; **H3 test edilemeyebilir**.
3. **Puanlama: `only_label`** (baştaki "Cevap:"/"Answer:", noktalama ve boşluk dışında cevap yalnızca tek bir
   etiket). Gerekçe: `label_at_start` EN B/C kalıbındaki ipucu tekrarlarını ("After X arrived, Y arrived.")
   geçerli, A kalıbındakileri geçersiz sayıyordu. `only_label` tekrarları üç kalıpta da aynı biçimde
   puanlıyor. Talimat "yalnızca bir kelime" diyor. Qwen-7B'de üç kural da aynı sonucu veriyor.
4. **Sürümler: `transformers` 5.24.1, `bitsandbytes` 0.50.2** (`requirements-colab.txt`; notebook 04 bunları
   Colab'da kuruyor). Gerekçe: Pilot 2 ve 3 bu sürümlerle çalıştı. Colab, Pilot 1 ile Pilot 2 arasında
   transformers'ı 5.24.0'dan 5.24.1'e güncellemişti; sürüm sabitlenmezse tam deney farklı bir sürümle çalışabilir.
5. **Deney bu ayarlarla dondurulur** (git etiketi `deney-dondur`).

### Pilot 1'in açık maddeleri

Pilot 1'den sonra açık bırakılan maddeler Pilot 2 ve 3'te ele alındı; son hâlleri yukarıdaki
kararlarda.

1. Kural a (Kumru EN %43,3; Qwen TR %23,3): Pilot 2'de prompt değişti ("Soruyu tekrar etme",
   "Türkçe olarak", cevap satırı). Qwen-3B yerine Qwen-7B geldi (karar 1). Kumru'nun geçersiz
   oranı bulgu olarak raporlanacak (karar 2).
2. Kural b: Tetiklenmedi; karar gerekmedi.
3. Kural c (20 + 5 cevap): Puanlama `only_label` oldu (karar 3).
4. Kural d (Qwen A: TR 2/10, EN 3/10): Qwen-7B'ye geçildi (karar 1).
5. Kural e (Kumru TR/EN, Qwen EN): Qwen EN'deki "after" ağırlığı Qwen-7B'de yok (EN'de en sık
   etiket %46,7). Kumru TR'nin hep "önce" yazması float32'de de değişmedi; Turkcell ölçütleri
   geçmediği için Kumru kaldı ve bu bulgu olarak raporlanacak (karar 2).
6. `max_new_tokens: 20` (Kumru EN'de 21/30 cevap kesilmiş görünüyor): Ayrı bir karar verilmedi;
   değer 20 olarak kaldı. `only_label` kuralında cevap tek bir etiket olmalı; uzun cevaplar
   kesilmese de geçersiz sayılır.
7. Diğer: —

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

## Pilot 2 sonuçları

**Notebook:** `notebooks/05_pilot.ipynb` → "Pilot 2" bölümü (kendi kurulum hücresiyle bağımsız çalışır; Pilot 1
hücreleri ve çıktıları değiştirilmedi) · **Çıktı:** `data/scored/pilot2_scored.jsonl` (180 satır, **yeni** kuralla)

> Pilot sonuçları **bulgu değildir** (10 vaka). Bu bölüm karar vermez.

### Ne yapıldı

- 180 ham cevap (10 vaka × 3 koşul × 2 dil × 3 model: Kumru-2B, Qwen2.5-3B-Instruct, Qwen2.5-7B-Instruct
  4-bit) okundu; her kaydın `user` ve `gold` alanının `pilot2_prompts.jsonl` ile aynı olduğu kontrol edildi.
- **Yeni kural** (`score_file`, `label_at_start: true`: etiket, baştaki "Cevap:"/"Answer:" atlandıktan sonra
  ilk kelime) ile puanlandı ve dosyaya yazıldı. Ham cevaplar değişmedi (notebookta kontrol ediliyor).
- Karşılaştırma için **eski kural** (cevapta tam olarak bir farklı etiket, yeri önemsiz) notebookta küçük bir
  yardımcı fonksiyon olarak yazıldı; `src/scoring.score`'un `label_at_start: false` sonucuyla 180 cevapta aynı.
  Eski kural dosyaya yazılmadı.
- Pilot 2 kullanıcı mesajı üç satırdır (ipuçları ⏎ soru ⏎ cevap satırı); ipucu cümlelerini ayıran satır Pilot 2
  bölümünde üç parçaya göre yazıldı, Pilot 1 hücresine dokunulmadı.
- İki kuralın farklı karar verdiği cevap: **18/180** (Kumru 17, Qwen-3B 1, Qwen-7B 0).
- Hiçbir cevap "Cevap:"/"Answer:" ile başlamıyor; önek atlama Pilot 2'de hiçbir cevabı etkilemedi.

Not: `config.yaml`'a `qwen7b` eklendiği ve `label_at_start: true` olduğu için Pilot 1 hücreleri bugün yeniden
çalıştırılırsa `pilot_qwen7b.jsonl` bulunamaz; ayrıca `pilot_scored.jsonl` yeni kuralla yeniden yazılırdı.
Pilot 1 hücreleri yeniden çalıştırılmamalı.

### Doğru sayısı ve geçersiz cevaplar (model × dil × koşul; her hücre **yeni / eski**)

| Model | Dil | A doğru | B doğru | C doğru | A geç. | B geç. | C geç. |
|---|---|---|---|---|---|---|---|
| Kumru | tr | 3 / 4 | 1 / 3 | 3 / 4 | 2 / 0 | 4 / 1 | 1 / 0 |
| Kumru | en | 0 / 4 | 3 / 4 | 4 / 4 | 10 / 0 | 3 / 2 | 0 / 0 |
| Qwen-3B | tr | 2 / 2 | 4 / 5 | 4 / 4 | 2 / 2 | 3 / 2 | 4 / 4 |
| Qwen-3B | en | 3 / 3 | 3 / 3 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| Qwen-7B | tr | 7 / 7 | 6 / 6 | 4 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| Qwen-7B | en | 8 / 8 | 4 / 4 | 7 / 7 | 0 / 0 | 0 / 0 | 0 / 0 |

### Geçersiz cevap oranı (model × dil)

| Model | Dil | Yeni kural | Eski kural | a: > %20 (yeni / eski) |
|---|---|---|---|---|
| Kumru | tr | 7/30 (%23,3) | 1/30 (%3,3) | **evet** / hayır |
| Kumru | en | 13/30 (%43,3) | 2/30 (%6,7) | **evet** / hayır |
| Qwen-3B | tr | 9/30 (%30,0) | 8/30 (%26,7) | **evet** / **evet** |
| Qwen-3B | en | 0/30 | 0/30 | hayır / hayır |
| Qwen-7B | tr | 0/30 | 0/30 | hayır / hayır |
| Qwen-7B | en | 0/30 | 0/30 | hayır / hayır |

- Qwen-3B TR geçersizleri: TR metne İngilizce "after" ×6 (Pilot 1'de 5; "Türkçe olarak" eklenmesine rağmen),
  "sınırlandırıcı" ×2, "sözcüklerden-belirlenemez" ×1 (eski kural bunu "belirlenemez" okuyor, yeni kural geçersiz sayıyor).
- Qwen-7B'nin 60 cevabının hepsi tek başına bir etiket; iki kural her cevapta aynı.

### Etiket dağılımı (geçerli cevaplar)

Gold dağılımı her model × dilde (30 metin): önce/before 12, sonra/after 9, belirlenemez/cannot be determined 9.

| Model | Dil | Kural | önce/before | sonra/after | belirlenemez/cbd | Geçerli | En sık / geçerli | e: ≥ %80 |
|---|---|---|---|---|---|---|---|---|
| Kumru | tr | yeni | 23 | 0 | 0 | 23 | %100 | **evet** |
| Kumru | tr | eski | 28 | 1 | 0 | 29 | %96,6 | **evet** |
| Kumru | en | yeni | 10 | 7 | 0 | 17 | %58,8 | hayır |
| Kumru | en | eski | 21 | 7 | 0 | 28 | %75,0 | hayır |
| Qwen-3B | tr | yeni | 12 | 7 | 2 | 21 | %57,1 | hayır |
| Qwen-3B | tr | eski | 12 | 7 | 3 | 22 | %54,5 | hayır |
| Qwen-3B | en | yeni = eski | 2 | 27 | 1 | 30 | %90,0 | **evet** |
| Qwen-7B | tr | yeni = eski | 23 | 5 | 2 | 30 | %76,7 | hayır |
| Qwen-7B | en | yeni = eski | 9 | 14 | 7 | 30 | %46,7 | hayır |

- Kumru TR'nin tek kelimelik cevaplarının hepsi "önce" (23/23); Kumru hiçbir dilde "belirlenemez/cannot be
  determined" yazmadı.
- Kumru EN'de yeni kuralla geçerli sayılan 17 cevabın **hepsi** cümle ("Before X arrived, Y arrived." /
  "After X arrived, Y arrived."); etiket bu kalıplarda ilk kelime olduğu için geçerli sayılıyor (aşağıda).

### Kural d — Qwen A koşulunda iki dilde de ≤ 4/10 doğru

| Model | A tr | A en | d |
|---|---|---|---|
| Qwen-3B | 2/10 | 3/10 | **Tetiklendi** |
| Qwen-7B | 7/10 | 8/10 | Tetiklenmedi |

İki puanlama kuralı burada aynı sonucu veriyor (Qwen modellerinin A koşulundaki cevaplarının hepsi tek kelime).
Qwen-3B Pilot 1'de de tetiklemişti (TR 2/10, EN 3/10); Pilot 2'de sayılar aynı.

### Kumru'nun cümleli cevapları

Cümleli cevap: normalleştirilmiş cevapta 3+ kelime (Pilot 1'deki tanım). Kumru'nun 60 cevabından **36'sı**
cümleli (TR 6, EN 30); öteki 24'ü tek kelime ("önce" ×23, "Ali" ×1, hepsi TR). Sınıflandırma ilk cümleye göre
(notebookta ipucu kalıplarıyla otomatik çözümlenip elle kontrol edildi). "Anlamca etiket": cümlenin Q1 için
söylediği.

| Sınıf | TR | EN | Toplam |
|---|---|---|---|
| (i) sorulan çift, özne Q1 | 4 | 5 | **9** |
| (ii) sorulan çift, özne Q2 (ters) | 0 | 1 | **1** |
| (iii) ipucu tekrarı / başka çift | 2 | 16 | **18** |
| (iv) diğer (hepsi soruyu tekrar ediyor) | 0 | 8 | **8** |

**(i) — 9 cevap.** Eski kuralın bulduğu etiket **9/9'da anlamca doğru** (cümlenin söylediğiyle aynı); gold ile
8/9 doğru.

| prompt_id | gold | raw_response | anlamca | eski | yeni |
|---|---|---|---|---|---|
| P01-tr-B, P01-tr-C | önce | Ali, Zeynep'ten önce geldi. | önce | önce ✔ | geçersiz |
| P01-en-A | before | Ali arrived before Zeynep. | before | before ✔ | geçersiz |
| P04-tr-A, P04-tr-B | önce | Ali, Umut'tan önce geldi. | önce | önce ✔ | geçersiz |
| P04-en-A, P04-en-B | before | Ali arrived before Umut. | before | before ✔ | geçersiz |
| P04-en-C | before | Before Umut arrived, Ali arrived. | before | before ✔ | before ✔ |
| P10-en-C | after | Before Selin, Deniz arrived. | before | before ✘ | before ✘ |

Yeni kural bu 9 cevaptan 7'sini geçersiz sayıyor; C kalıbındaki 2'sini ("Before …") geçerli sayıyor.

**(ii) — 1 cevap.** P05-en-C (gold before): "Before Kaan arrived, Umut arrived." = Umut Kaan'dan önce, yani
Kaan **sonra**. İki kural da "before" okuyor ve **doğru** sayıyor; anlamca etiket "after" (yanlış cevap).

**(iii) — 18 cevap; hepsi bir ipucu cümlesinin birebir tekrarı** (sorulan çift hakkında değil). Örnekler:
P02-tr-A "Ali, Burcu'dan önce geldi." (soru Ali–Zeynep), P05-tr-B "Kaan geldikten sonra Selin geldi. Selin
geldikten sonra Umut geldi.", P05-en-A "Kaan arrived before Selin. Selin arrived before Umut.", P07-en-B
"After Zeynep arrived, Umut arrived." (soru Mert–Zeynep), P09-en-C "Before Mert arrived, Deniz arrived.
Before Burcu arrived" (kesik). Eski kural 18'inin hepsini geçerli sayıyor (6'sı "doğru"); yeni kural EN B/C
kalıbındaki **14'ünü** geçerli sayıyor (5'i "doğru": P01-en-C, P07-en-B, P08-en-B, P09-en-C, P10-en-B), çünkü
"After …" / "Before …" ile başlıyorlar.

**(iv) — 8 cevap; hepsi soruyu tekrar ediyor** (EN A ve B): 6'sı "Did X arrive before Y?" biçiminde (2'si
ardından "Do not repeat the question." da yazıyor), 2'si "Did Ali arrive before or after Zeynep? Do not repeat
the question." (iki etiket). Eski kural
6'sını "before" ile geçerli sayıyor (P09-en-A "doğru"); yeni kural 8'ini de geçersiz sayıyor.

### İki puanlama kuralının karşılaştırması

180 cevap elle okunarak iki "insan okuması" yazıldı (notebook P2 Adım 9):

- **İçerik okuması:** cevap soruya bir yargı veriyorsa o etiket — tek başına etiket, ya da Kumru'nun (i)/(ii)
  cümlelerinde cümlenin anlamca etiketi; (iii), (iv) ve "Ali", "sınırlandırıcı" gibi cevaplar cevap değil.
- **Biçim okuması:** talimat "yalnızca bir kelime" dediği için yalnızca tek başına yazılmış etiket cevap.
- **Sınırda** (dışarıda bırakıldı, 7, hepsi Qwen-3B TR): "after" ×6 (iki kural da geçersiz) ve
  "sözcüklerden-belirlenemez" (eski: belirlenemez, doğru; yeni: geçersiz).

Kuralın kararı (geçerli mi, hangi etiket) insanınkiyle karşılaştırıldı (n = 173):

| İnsan okuması | Kural | Uyuşmayan | Kural geçerli, insan cevap değil | Kural geçersiz, insan cevap | Etiket farklı | Uyuşmayıp "doğru" sayılan |
|---|---|---|---|---|---|---|
| İçerik | yeni | **22** | 14 | 7 | 1 | 6 |
| İçerik | eski | **25** | 24 | 0 | 1 | 8 |
| Biçim | yeni | **17** | 17 | 0 | 0 | 7 |
| Biçim | eski | **34** | 34 | 0 | 0 | 16 |

- Uyuşmazlıkların **hepsi Kumru'da**; Qwen-3B ve Qwen-7B'de iki kural da (sınırdakiler dışında) insanla tam uyuşuyor.
- **Yeni kuralın hataları:** (a) EN B/C kalıbındaki 14 ipucu tekrarını geçerli sayıyor (etiket kalıbın ilk
  kelimesi) — Pilot 1'de P04-en-C ile görülen sınırın büyümüş hâli; (b) içerik okumasına göre doğru cevap veren
  7 cümleyi ("Ali, Zeynep'ten önce geldi.") geçersiz sayıyor; (c) P05-en-C'yi ters okuyor.
- **Eski kuralın hataları:** ipucu tekrarlarının 18'ini ve soru tekrarlarının 6'sını geçerli sayıyor; P05-en-C'yi
  ters okuyor. İçerik okumasında geçerli bir cevabı reddettiği hiç yok.
- Kumru EN'de yeni kuralla "doğru" sayılan 7 cevabın yalnızca 1'i (P04-en-C) soruya içerikçe doğru cevap;
  5'i ipucu tekrarı, 1'i (P05-en-C) ters anlamlı. Eski kuralla 12 "doğru"nun 4'ü içerikçe doğru cevap.

### Süre

| Model | `seconds` toplamı (60 metin) | Ortalama | 300 metin tahmini |
|---|---|---|---|
| Kumru-2B | 15,1 sn | 0,252 sn | ~76 sn (~1,3 dk) |
| Qwen2.5-3B | 7,5 sn | 0,125 sn | ~37 sn (~0,6 dk) |
| Qwen2.5-7B (4-bit) | 18,2 sn | 0,304 sn | ~91 sn (~1,5 dk) |

`seconds` yalnızca üretim süresidir; model yükleme dahil değildir. Süre bir sorun değil.

### Açık kararlar (Pilot 2)

Pilot 2'den sonraki kararlar "Pilot 3 hazırlığı (Aleyna)" → "Kararlar" bölümünde; son kararlar
raporun başındaki "Açık kararlar" bölümünde.

## Pilot 3 hazırlığı (Aleyna)

### Kararlar (Pilot 2'den sonra, ikimiz)

- **Qwen-7B'ye geçildi** (kural d: Qwen-3B'de A 2/10 ve 3/10; Qwen-7B'de 7/10 ve 8/10). Tam deneyde iki
  model olur: bir Türkçe model ve Qwen-7B (4-bit). `qwen` (3B) `config.yaml`'da Pilot 1 ve 2 kayıtları için
  şimdilik duruyor; dondururken çıkarılır.
- **Türkçe model Pilot 3'le seçilir.** Pilot 3'te yalnızca Türkçe model adayları, Pilot 2 metinleriyle
  (`pilot2_prompts.jsonl`, 60 metin) çalışır: **Kumru float32** ve **Turkcell-LLM-7b-v1 (4-bit)**.
- **Ölçütler** (yapı farklarına bakılmaz; yeni puanlama kuralıyla): (1) geçersiz oranı her dilde %20'nin
  altında, (2) üç etiketin üçünü de kullanıyor, (3) A koşulunda her dilde 10'da 5 ya da daha fazla doğru.
- **Karar kuralı:** Kumru float32 ölçütleri geçerse Kumru kalır; geçemez ama Turkcell geçerse Turkcell'e
  geçilir; ikisi de geçemezse Kumru kalır ve bu bir bulgu olarak yazılır.

### Puanlama: `only_label` (cevap yalnızca bir etiket)

- **Kural:** Baştaki cevap satırı ("Cevap:"/"Answer:"), noktalama ve boşluk atıldıktan sonra cevap tam olarak
  bir etiket olmalı. `config.yaml` → `scoring.rule: only_label`. Önceki kurallar aynı ayarla seçilebilir
  (`rehber`: Pilot 1, `label_at_start`: Pilot 2); üçü de `tests/test_scoring.py`'de ayrı tablolarla sınanıyor.
- **Neden:** `label_at_start` İngilizce ipucu tekrarlarını koşula göre farklı puanlıyordu: B ve C kalıpları
  etiketle başladığı için ("After X arrived, Y arrived.", "Before Y arrived, X arrived.") geçerli, A kalıbı
  ("X arrived before Y.") geçersiz sayılıyordu. Bu, koşullar arasında yapı farkı olmayan yerde fark yaratır.
  `only_label` üç kalıbı da geçersiz sayar (`test_clue_echo_same_in_all_conditions`).
- **Bedeli:** "Sonra, sonra" gibi tekrarlar ve cümleli cevaplar ("It cannot be determined.") da geçersiz.
  Talimat "yalnızca bir kelime" dediği için kabul edildi.
- **Pilot 2'de etkisi:** Qwen-7B ve Qwen-3B'de üç kural aynı sonucu veriyor (Qwen-3B TR'de `rehber` farklı).
  Kumru EN'nin 30 cevabının hepsi cümle olduğu için `only_label`'da hepsi geçersiz (`label_at_start`'ta 13).

| Pilot 2 | Kural | Kumru TR | Kumru EN | Qwen-7B TR | Qwen-7B EN |
|---|---|---|---|---|---|
| Geçersiz | rehber / label_at_start / only_label | 1 / 7 / 7 | 2 / 13 / 30 | 0 / 0 / 0 | 0 / 0 / 0 |
| Doğru | rehber / label_at_start / only_label | 11 / 7 / 7 | 12 / 7 / 0 | 17 / 17 / 17 | 19 / 19 / 19 |

### Model ayarları

- **Kumru `dtype: float32`:** Rehber'in kuralı ("Pilotta float16 ile anlamsız cevaplar gelirse float32'ye
  geç"). Ayar yalnızca Kumru'da, `generation.dtype`'ın (float16) yerine geçer; 2B model float32'de T4'e sığar.
  Pilot 1 ve 2'deki Kumru cevapları float16 iledir.
- **Turkcell bitiş token'ı (`stop_tokens: ["<|im_end|>"]`):** Modelin `generation_config.json`'unda bitiş
  token'ı `</s>` (id 2), ama sohbet şablonu her mesajı `<|im_end|>` ile bitiriyor; modelin kendi README'si de
  üretimde `eos_token_id=<|im_end|>` veriyor. Bu verilmeseydi model cevabı yazdıktan sonra durmaz, 20 token'a
  kadar devam ederdi ve `only_label` kuralında doğru cevaplar bile geçersiz sayılırdı; bu, modelin değil
  bizim ayarımızın hatası olurdu. `<|im_end|>` modelin kendi bitiş token'larına **eklenir** (Turkcell'de
  `[2, 48352]`); `stop_tokens` olmayan modellerde (Kumru, Qwen) üretim değişmez. Tokenizer'da olmayan bir
  token yazılırsa kod hata verir.
- **Turkcell:** `TURKCELL/Turkcell-LLM-7b-v1`, revision `c84d2a719b909041f3a0e9c54f5bc4b4955bb31a`,
  Apache-2.0, izin gerektirmiyor; Mistral-7B tabanlı, Türkçe talimat verisiyle ince ayarlı; 4-bit (NF4).
  Örnekleme ayarı ya da `repetition_penalty` içermiyor.
- **Sürümler:** Notebook 04 artık `transformers` ve `bitsandbytes`'ı `requirements-colab.txt`'teki
  sürümlerle kuruyor (Colab, Pilot 1 ile Pilot 2 arasında transformers'ı 5.24.0'dan 5.24.1'e güncelledi).
- **Notebook 04:** `RUN = "pilot3"` (cevaplar `pilot3_kumru.jsonl`, `pilot3_turkcell.jsonl`),
  `PROMPTS = "pilot2"`, `MODELS = ["kumru", "turkcell"]`; modeller tek hücrede `MODELS` sırasıyla çalışıyor.

**Not (notebook 05):** `scoring.label_at_start` ayarı `scoring.rule` oldu ve `config.yaml`'a `turkcell`
eklendi; Pilot 2 bölümünün kurulum hücresi (`label_at_start` ve `list(cfg["models"])`) bugünkü config ile
yeniden çalışmaz. Çıktılar kayıtlı; Pilot 3 bölümü yeni ayarla yazılmalı.

## Pilot 3 sonuçları

**Notebook:** `notebooks/05_pilot.ipynb` → "Pilot 3" bölümü (kendi kurulum hücresiyle bağımsız çalışır; Pilot 1 ve
Pilot 2 hücreleri yeniden çalıştırılmadı) · **Çıktı:** `data/scored/pilot3_scored.jsonl` (180 satır, `only_label`)

> Pilot sonuçları **bulgu değildir** (10 vaka). Ölçütler yapı farklarına bakılmadan değerlendirildi. Bu bölüm karar vermez.

### Ne yapıldı

- 180 ham cevap güncel kuralla (`score_file`, `scoring.rule: only_label`) puanlandı: `pilot3_kumru` (Kumru-2B,
  float32), `pilot3_turkcell` (Turkcell-LLM-7b-v1, 4-bit) ve karşılaştırma için `pilot2_qwen7b` (Qwen2.5-7B,
  4-bit; **Pilot 2 cevapları**, yeniden çalıştırılmadı). Her kaydın `user` ve `gold` alanının `pilot2_prompts.jsonl`
  ile aynı olduğu kontrol edildi; ham cevaplar değişmedi.
- Kumru'nun float32 ile çalıştığı notebook 04'ün ayar tablosunda görülüyor (`kumru … float32`); metin başına
  üretim süresi de float16'ya göre iki katı (aşağıda).

### Doğru sayısı ve geçersiz cevaplar (model × dil × koşul)

| Model | Dil | A doğru | B doğru | C doğru | A geç. | B geç. | C geç. | Toplam doğru /30 | Toplam geç. /30 |
|---|---|---|---|---|---|---|---|---|---|
| Kumru (float32) | tr | 3 | 1 | 3 | 2 | 4 | 1 | 7 | 7 |
| Kumru (float32) | en | 0 | 0 | 0 | 10 | 10 | 10 | 0 | 30 |
| Turkcell (4-bit) | tr | 0 | 0 | 0 | 10 | 10 | 10 | 0 | 30 |
| Turkcell (4-bit) | en | 0 | 0 | 1 | 10 | 9 | 8 | 1 | 27 |
| Qwen-7B (4-bit, Pilot 2) | tr | 7 | 6 | 4 | 0 | 0 | 0 | 17 | 0 |
| Qwen-7B (4-bit, Pilot 2) | en | 8 | 4 | 7 | 0 | 0 | 0 | 19 | 0 |

### Etiket dağılımı (geçerli cevaplar)

Gold dağılımı her model × dilde (30 metin): önce/before 12, sonra/after 9, belirlenemez/cannot be determined 9.

| Model | Dil | önce/before | sonra/after | belirlenemez/cbd | Geçerli |
|---|---|---|---|---|---|
| Kumru | tr | 23 | 0 | 0 | 23 |
| Kumru | en | 0 | 0 | 0 | 0 |
| Turkcell | tr | 0 | 0 | 0 | 0 |
| Turkcell | en | 3 | 0 | 0 | 3 |
| Qwen-7B | tr | 23 | 5 | 2 | 30 |
| Qwen-7B | en | 9 | 14 | 7 | 30 |

### Üç ölçüt (dil başına)

a: geçersiz oranı %20'nin altında · b: üç etiketin üçü de kullanılıyor · c: A koşulunda ≥ 5/10 doğru.

| Model | Dil | Geçersiz | a | Kullanılan etiket | b | A doğru | c | Üçü de |
|---|---|---|---|---|---|---|---|---|
| Kumru (float32) | tr | 7/30 (%23,3) | ❌ | 1/3 | ❌ | 3/10 | ❌ | ❌ |
| Kumru (float32) | en | 30/30 (%100) | ❌ | 0/3 | ❌ | 0/10 | ❌ | ❌ |
| Turkcell (4-bit) | tr | 30/30 (%100) | ❌ | 0/3 | ❌ | 0/10 | ❌ | ❌ |
| Turkcell (4-bit) | en | 27/30 (%90) | ❌ | 1/3 | ❌ | 0/10 | ❌ | ❌ |
| Qwen-7B (4-bit, Pilot 2) | tr | 0/30 (%0) | ✅ | 3/3 | ✅ | 7/10 | ✅ | ✅ |
| Qwen-7B (4-bit, Pilot 2) | en | 0/30 (%0) | ✅ | 3/3 | ✅ | 8/10 | ✅ | ✅ |

- **Kumru float32** ve **Turkcell** hiçbir dilde hiçbir ölçütü geçmiyor (12 hücrenin 12'si ❌).
- **Qwen-7B** yeni kuralla da iki dilde üç ölçütü geçiyor; 60 cevabının hepsi tek başına bir etiket olduğu için
  `only_label` sonucu Pilot 2'deki (`label_at_start`) ile aynı.

### Geçersiz cevap türleri

Her geçersiz cevaba bir tür verildi; sıra: boş → soru/ipucu tekrarı (cevapta "?" ya da ilk cümle bu metnin bir
ipucu cümlesi/soru satırı cümlesiyle birebir aynı) → yanlış dil → cümle (3+ kelime) → diğer. Otomatik
sınıflandırma, 60'ar cevabın tam listesiyle elle kontrol edildi (notebook P3 Adım 4).

| Model | Dil | Boş | Soru/ipucu tekrarı | Yanlış dil | Cümle | Diğer | Geçersiz |
|---|---|---|---|---|---|---|---|
| Kumru | tr | 0 | 2 | 0 | 4 | 1 | 7 |
| Kumru | en | 0 | 24 (soru 8, ipucu 16) | 0 | 6 | 0 | 30 |
| Turkcell | tr | 0 | 3 | 0 | 27 | 0 | 30 |
| Turkcell | en | 0 | 0 | 27 | 0 | 0 | 27 |
| Qwen-7B | tr / en | 0 | 0 | 0 | 0 | 0 | 0 |

**Kumru** (Pilot 2'deki cevaplarla aynı; aşağıda):

- Soru tekrarı: P01-en-B "Did Ali arrive before or after Zeynep? Do not repeat the question.", P03-en-A "Did Cem
  arrive before Selin?"
- İpucu tekrarı: P02-tr-A "Ali, Burcu'dan önce geldi." (soru Ali–Zeynep), P05-en-A "Kaan arrived before Selin.
  Selin arrived before Umut.", P01-en-C "Before Zeynep arrived, Ece arrived. Before Selin arrived" (kesik)
- Cümle (10'unun hepsi sorulan çift hakkında): P01-tr-B "Ali, Zeynep'ten önce geldi.", P01-en-A "Ali arrived
  before Zeynep.", P10-en-C "Before Selin, Deniz arrived."
- Diğer: P02-tr-B "Ali"

**Turkcell:**

- Yanlış dil (EN metinlerin **27/27** geçersizi Türkçe; 13'ünün ilk cümlesi sorulan çift hakkında): P01-en-A
  "Ali, Zeynep'ten önce geldi.", P01-en-B "Ali'nin Zeynep'ten önce gelip gelmediğini belirlemek için verilen
  bilgileri analiz edelim:", P08-en-B "Cevap: önce.", P10-en-C "Selam."
- Cümle (TR; 20'sinin ilk cümlesi sorulan çift hakkında): P01-tr-A "Ali, Zeynep'ten önce geldi.", P01-tr-B "Ali,
  Zeynep'ten sonra geldi.", P05-tr-B "Kaan, Selin geldikten sonra geldi."
- İpucu tekrarı: P04-tr-A "Ali, Deniz'den önce geldi." (soru Ali–Umut), P07-tr-A "Zeynep, Kaan'dan önce geldi.
  Kaan, Mert'ten önce geldi", P08-tr-C "Cem gelmeden önce Selin geldi."
- Turkcell'in yalnızca 3 cevabı tek başına bir etiket: P03-en-B, P03-en-C, P09-en-C ("before"; 1'i doğru).
  TR metinlere hiç tek kelimelik cevap vermedi.

### Kumru float16 (Pilot 2) ile float32 (Pilot 3)

Aynı 60 metinde **değişen cevap: 0/60** — float32 cevapları float16 cevaplarıyla karakteri karakterine aynı.
Bu yüzden güncel kuralla puanlar ve etiket dağılımı da aynı:

| Dil | dtype | önce/before | sonra/after | belirlenemez/cbd | Geçerli | Doğru | A doğru |
|---|---|---|---|---|---|---|---|
| tr | float16 (P2) | 23 | 0 | 0 | 23 | 7 | 3 |
| tr | float32 (P3) | 23 | 0 | 0 | 23 | 7 | 3 |
| en | float16 (P2) | 0 | 0 | 0 | 0 | 0 | 0 |
| en | float32 (P3) | 0 | 0 | 0 | 0 | 0 | 0 |

Biçim de aynı: TR'de 24 tek kelime ("önce" ×23, "Ali" ×1) ve 6 cümle; EN'de 30 cevabın 30'u cümle. Rehber'in
kuralındaki "float32'ye geç" adımı Kumru'nun cevaplarını değiştirmedi; Kumru'nun "önce" eğilimi ve EN'deki
tekrarlar float16'dan kaynaklanmıyor.

### Süre

| Model | `seconds` toplamı (60 metin) | Ortalama | 300 metin tahmini |
|---|---|---|---|
| Kumru-2B (float32) | 32,6 sn | 0,543 sn | ~163 sn (~2,7 dk) |
| Turkcell-LLM-7b-v1 (4-bit) | 46,7 sn | 0,779 sn | ~234 sn (~3,9 dk) |
| Qwen2.5-7B (4-bit, Pilot 2) | 18,2 sn | 0,304 sn | ~91 sn (~1,5 dk) |

`seconds` yalnızca üretim süresidir; model yükleme dahil değildir. Notebook 04'ün yazdırdığı toplam süre Kumru
99 sn, Turkcell 211 sn (`seconds` toplamından fazlası üretim dışındaki işler). Kumru'nun metin başına süresi float16'da 0,252 sn idi (Pilot 2). Süre bir sorun değil.
