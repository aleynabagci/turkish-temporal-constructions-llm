# Proje Planı: Türkçe Zaman Yapıları Deneyi

**Durum:** Taslak (hocaya gösterilmedi) · **Yazan:** Aleyna · **Onaylayan:** Miray (bekliyor)

Bu plan, deney sonuçları görülmeden önce yazılmıştır. Amaç soruyu, koşulları, modelleri ve
puanlama kuralını baştan sabitlemektir. Planda sayısal sonuç tahmini yoktur; beklentiler
yalnızca hipotez olarak yazılmıştır.

Kaynak belgeler: *Proje Tanımı* (3 Aralık 2026), *Proje Kararları ve Yol* (4 Aralık 2026),
*Aşama Rehberi* (4 Aralık 2026), *Aşama 3 raporu* (`reports/asama-03.md`). Her bölümün
sonunda hangi belgeden geldiği yazılıdır.

---

## 1. Grup, proje ve çalışma başlığı

| | |
|---|---|
| **Ders** | SEC 401.2 Yapay Zeka (ALKÜ Bilgisayar Mühendisliği), isteğe bağlı bonus proje |
| **Grup** | Miray, Aleyna |
| **Proje seçeneği** | Proje 2: Zamansal akıl yürütme (LLM) |
| **Çalışma başlığı** | Aynı sıra, farklı yapı: Türkçe zaman yapılarında LLM akıl yürütmesi |
| **Teslim** | Public GitHub reposu + README raporu + 5–10 dakikalık video |
| **Repo** | `turkish-temporal-constructions-llm` |

*Kaynak: Proje Tanımı; Proje Kararları §2.*

## 2. Araştırma sorusu

> Aynı zaman ilişkisi farklı Türkçe yapılarla ifade edildiğinde dil modellerinin doğruluğu
> değişir mi?

Bir model zaman sırasını gerçekten çıkarıyorsa, ilişkiyi anlatan dil bilgisi yapısı değişince
cevabı değişmemelidir. Türkçe bu soru için uygundur:

- Zaman ilişkisi kelimeyle değil, ekle kurulur: "Ali'den önce", "geldikten sonra",
  "gelmeden önce".
- "-meden önce" yapısındaki "-me", olumsuzluk ekiyle aynı biçimdedir; model bunu "gelmedi"
  diye yanlış okuyabilir.
- Zarf-fiil yapılarında cümlede ilk geçen kişi, olayda ilk olan kişi olmayabilir. Bu, yüzeysel
  "ilk anılan önce gelir" kestirmesini sınar.

Aynı vakaların İngilizce karşılıkları da çalıştırılır. Böylece bulunan bir zorluğun Türkçeye
mi özgü olduğu, yoksa yapının kendisinden mi kaynaklandığı ayırt edilir.

*Kaynak: Proje Tanımı.*

## 3. Hipotezler

Aşağıdakiler deney öncesi beklentilerdir; sonuçlar bunları doğrulayabilir de, çürütebilir de.

- **H1:** Türkçede doğruluk en yüksek "-den önce" (A) koşulunda, en düşük "-meden önce" (C)
  koşulunda olacak.
- **H2:** A, B ve C arasındaki fark Türkçede İngilizceden daha büyük olacak.
- **H3:** Türkçe uyarlanmış model, çok dilli modele göre yapılar arasında daha az fark
  gösterecek. Modeller arasında büyük bir boyut farkı (2B / 7B) ve sayısal biçim farkı
  (float16 / 4-bit) olduğu için bu karşılaştırma dikkatli yorumlanacak. Pilotta Kumru biçim
  talimatına çoğunlukla uymadı; geçersiz cevap çok olursa H3 test edilemeyebilir
  (`reports/pilot.md` → "Açık kararlar").
- **H4:** "Belirlenemez" vakalarında modeller sık sık tahmin yürütecek.

*Kaynak: Proje Tanımı.*

## 4. Temel problem

Senaryo: birkaç kişinin laboratuvara geliş sırası. Modele "önce" ilişkisi bildiren ipuçları
verilir ve iki kişi arasındaki sıra sorulur. Fiil her zaman "gelmek"tir.

**Yapılandırılmış örnek (vaka kaydı):**

```json
{"id": "V001", "people": ["Burcu", "Ali", "Cem", "Deniz"],
 "clues": [["Burcu", "Ali"], ["Ali", "Cem"], ["Cem", "Deniz"]],
 "question": ["Deniz", "Ali"], "answer": "sonra"}
```

- `clues` içindeki her `[X, Y]` çifti "X, Y'den önce geldi" demektir. Listenin sırası,
  metinlerdeki ipucu sırasıdır.
- `question: [Q1, Q2]` "Q1, Q2'den önce mi geldi, sonra mı?" demektir.

**Soru:** Deniz, Ali'den önce mi geldi, sonra mı?

**Doğru cevap:** `sonra`

**Doğru cevabı kim bulur?** Yapay zekâ modeli değil, sabit kurallı bir program
(`src/solver.py`). Program metni okumaz; vakanın yapılandırılmış hâlini okur. Kişilerin bütün
olası geliş sıralarını dener (5 kişi için 5! = 120) ve ipuçlarının hepsine uyanları alır:

| Uyan sıralamalarda durum | Cevap |
|---|---|
| Q1 her sıralamada Q2'den önce | `önce` |
| Q1 her sıralamada Q2'den sonra | `sonra` |
| Sıralamalar arasında farklı | `belirlenemez` |
| Hiç sıralama uymuyor (çelişki) | Vaka atılır |

Cevap her zaman üç etiketten biridir: **önce / sonra / belirlenemez**
(EN: **before / after / cannot be determined**).

*Kaynak: Proje Tanımı; Aşama Rehberi Bölüm B ve Aşama 3.*

## 5. Koşullar

Deneyin tek değişkeni ipucu cümlesinin dil bilgisi yapısıdır. Her vaka üç koşulda ve iki dilde
yazılır (vaka başına 6 metin). Metinler elle yazılmaz; aynı vaka kaydından sabit şablonlarla
üretilir.

| Koşul | Yapı | Türkçe şablon | İngilizce şablon | Değişen | Sabit kalan |
|---|---|---|---|---|---|
| **A** | -den önce (isim + ayrılma hâli) | `{X}, {Y_den} önce geldi.` | `{X} arrived before {Y}.` | Yalnızca ipucu cümlesinin kalıbı. En basit yapı; karşılaştırma için temel çizgi. | Kişiler, ipuçlarının sırası, soru, talimat, sistem mesajı, doğru cevap |
| **B** | -dikten sonra (zarf-fiil) | `{X} geldikten sonra {Y} geldi.` | `After {X} arrived, {Y} arrived.` | Yalnızca ipucu cümlesinin kalıbı. Olaylar gerçekleştiği sırayla anılır. | Kişiler, ipuçlarının sırası, soru, talimat, sistem mesajı, doğru cevap |
| **C** | -meden önce (zarf-fiil) | `{Y} gelmeden önce {X} geldi.` | `Before {Y} arrived, {X} arrived.` | Yalnızca ipucu cümlesinin kalıbı. Sonra gelen kişi cümlede önce anılır; "-me" olumsuzluk ekiyle aynı biçimde. | Kişiler, ipuçlarının sırası, soru, talimat, sistem mesajı, doğru cevap |

Üç koşulda da ortak olan metin parçaları (karakteri karakterine aynı):

| Parça | Türkçe | İngilizce |
|---|---|---|
| Sistem mesajı | Sen mantık sorularını yanıtlayan bir asistansın. Yalnızca istenen kelimeyi yaz. | You are an assistant that answers logic questions. Write only the requested word. |
| Soru ve talimat | Soru: {Q1}, {Q2_den} önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez. | Question: Did {Q1} arrive before or after {Q2}? Do not repeat the question. Write only one of these: before, after, cannot be determined. |
| Cevap satırı | Cevap: | Answer: |

Kullanıcı mesajı: ipucu cümleleri aralarında boşlukla tek paragraf, bir satır sonu, soru ve
talimat, bir satır sonu, cevap satırı. Bütün modeller için aynı sistem mesajı kullanılır;
Türkçe soruda Türkçe, İngilizce soruda İngilizce etiketler istenir.

**Pilottan sonra değişti (Aşama 7):** Pilot 1'de soru satırı talimatla bitiyordu ve cevap satırı
yoktu. Üç ek yapıldı:

- **"Soruyu tekrar etme." / "Do not repeat the question.":** Kumru İngilizce metinlerin 28/30'unda
  soruyu yeniden yazıyordu ("Did X arrive before Y?"); puanlama sorudaki "before"ı cevap sanıyordu.
- **"Türkçe olarak" (yalnızca Türkçe metinlerde):** Qwen-3B Türkçe metinlerin 7/30'una İngilizce
  cevap verdi ("after", "afternoon"). Ek İngilizce metinlerde yoktur; iki dil arasındaki talimat
  farkı karşılaştırmada not edilir.
- **Cevap satırı ("Cevap:" / "Answer:"):** Mesaj soruyla bitince modeller soruyu ya da ipuçlarını
  sürdürüyordu; son satır cevap satırı olunca beklenen devam cevabın kendisidir.

Ekler üç koşulda karakteri karakterine aynıdır; koşullar arasında hâlâ yalnızca ipucu kalıbı
değişir. Pilot 1 metinleri ve cevapları değiştirilmeden saklanır (`pilot_prompts.jsonl`,
`data/responses/pilot_*.jsonl`); yeni metinler `pilot2_prompts.jsonl`. Ayrıntı: `reports/pilot.md`.

*Kaynak: Proje Tanımı; Proje Kararları §2; Aşama Rehberi Aşama 4 ve 7; `reports/pilot.md`.*

## 6. Modeller

| Kısa ad | Tam ad | Tür | Boyut | Lisans | Erişim yöntemi |
|---|---|---|---|---|---|
| `kumru` | `vngrs/Kumru-2B` | Türkçe uyarlanmış, instruct | 2B | Apache-2.0 | Hugging Face'ten açık ağırlık; Google Colab (T4 GPU) üzerinde `transformers` ile; izin gerektirmez |
| `qwen7b` | `Qwen/Qwen2.5-7B-Instruct` | Çok dilli, instruct | 7B (4-bit, NF4) | Apache-2.0 | Hugging Face'ten açık ağırlık; Google Colab (T4 GPU) üzerinde `transformers` ve `bitsandbytes` ile; izin gerektirmez |

**Üretim ayarları (iki model için aynı):** greedy çözümleme (`do_sample=False`),
`max_new_tokens=20`, `float16` (Qwen-7B'de ağırlıklar 4-bit, hesaplama float16),
`repetition_penalty=1.0`, her metin bir kez çalıştırılır. Greedy çözümlemede rastgelelik
olmadığı için aynı metin her çalıştırmada aynı cevabı verir. Mesajlar her modelin kendi sohbet
şablonuyla (`apply_chat_template`) biçimlendirilir.

**Kayıt:** Her cevabın yanında model kısa adı, tam adı ve Hugging Face revision kodu (40
karakterlik commit kodu), süre ve çalıştırma zamanı saklanır. Modeller ilk çalıştırmada
alınan revision koduyla yüklenir; böylece deney aynı ağırlıklarla tekrarlanabilir.

**Seçim gerekçesi:** Kumru hocanın listesinde, instruct ve ücretsiz Colab'da çalışıyor
(Kanarya instruct olmadığı için elendi). Qwen2.5-3B hocanın saydığı Qwen ailesinden; 1.5B'den
güçlü ama boyutu Kumru'ya yakın ve T4'e sıkıştırmasız sığıyor (yaklaşık 7 GB).

**Yedek plan (pilottan sonra karar verilir):** Qwen-3B pilotta A koşulunda iki dilde de
10'da 4 ya da daha az doğru yaparsa, Qwen yerine `Qwen/Qwen2.5-7B-Instruct` 4-bit yüklemeyle
kullanılır (Kumru değişmez). Model, pilotun genel başarısına göre seçilir; yapılar
arasındaki farka bakılarak seçilmez. Karar ve gerekçesi `reports/pilot.md`'ye ve README'nin
sınırlılıklar bölümüne yazılır.

**Pilottan sonra karar (Aşama 7):** Yedek plan uygulandı. Qwen2.5-3B A koşulunda TR 2/10, EN
3/10 doğru yaptı; yerine Qwen2.5-7B-Instruct (4-bit) geçti (A: TR 7/10, EN 8/10). Türkçe model
Kumru-2B olarak kaldı, float16: Pilot 3'te float32 Kumru'nun cevaplarını değiştirmedi, yedek
olarak denenen Turkcell-LLM-7b-v1 (4-bit) ölçütleri geçmedi. Kararlar yapılar arasındaki farka
bakılmadan verildi; gerekçeleri `reports/pilot.md` → "Açık kararlar".

*Kaynak: Proje Kararları §2 ve §3; Aşama Rehberi Aşama 6 ve 7; `reports/pilot.md`.*

## 7. Test seti ve puanlama

### 7.1 Vakalar

| | Pilot | Tam set |
|---|---|---|
| Vaka sayısı | 10 (`P01` … `P10`) | 50 (`V001` … `V050`) |
| Seed | `pilot_seed: 7` | `seed: 42` |
| Metin sayısı (× 2 dil × 3 koşul) | 60 | 300 |
| Model çağrısı (× 2 model) | 120 | 600 |

Pilot ve tam set farklı seed'lerle üretilir; pilot vakaları tam sete karışmaz.

**Kişi sayısı × etiket ortak kotası** (tam set; parantez içinde pilot):

| | önce | sonra | belirlenemez | Toplam |
|---|---|---|---|---|
| 3 kişi | 6 (1) | 5 (1) | 5 (1) | 16 (3) |
| 4 kişi | 6 (2) | 6 (1) | 5 (1) | 17 (4) |
| 5 kişi | 5 (1) | 6 (1) | 6 (1) | 17 (3) |
| **Toplam** | **17 (4)** | **17 (3)** | **16 (3)** | **50 (10)** |

Her (kişi sayısı, etiket) hücresi ayrı doldurulur. Neden: ayrı etiket ve kişi sayısı
kotalarıyla 3 kişilik vakaların çoğu "belirlenemez", 4 kişilik vakaların çoğu "önce" çıkıyordu;
sonuçlarda kişi sayısının etkisiyle etiketin etkisi birbirine karışacaktı. Ortak kota ile iki
etken birbirinden bağımsız kalır. Kotalar `config.yaml`'da `joint_quotas_full` ve
`joint_quotas_pilot` olarak durur.

**Vaka kuralları:**

- Her vakada 3–5 kişi; isimler aşağıdaki 10 isimlik listeden rastgele seçilir.
- Çelişkisiz ipucu üretmek için gizli bir gerçek sıra seçilir; ipuçları bu sıraya uyan
  çiftlerden rastgele alınır. Doğru cevabı yine de her zaman çözücü bulur.
- İpucu sayısı en az max(2, kişi sayısı − 2); en çok 4 ve en çok (olası çift sayısı − 1).
  Soru için en az bir çift boşta kalır; bu yüzden 3 kişilik vakalarda hep 2 ipucu olur.
- Her kişi en az bir ipucunda geçer.
- Soru çifti ipuçlarında doğrudan (iki yönde de) geçmez; model en az iki ipucunu birleştirmek
  zorunda kalır.
- Gereksiz ipucu yoktur: hiçbir ipucu diğer ipuçlarından çıkarılamaz (örneğin A<B ve B<C
  varken A<C ipucu olarak verilmez). Böylece her ipucu cevaba katkı verir ve belirli cevaplar
  en az iki adım akıl yürütme gerektirir.
- Vaka üretici, ortak kotadaki her (kişi sayısı, etiket) hücresi dolana kadar aday üretir.

**İsimler (ayrılma hâli ekli biçimleriyle):** Ali (Ali'den), Burcu (Burcu'dan), Cem (Cem'den),
Deniz (Deniz'den), Ece (Ece'den), Mert (Mert'ten), Selin (Selin'den), Umut (Umut'tan),
Zeynep (Zeynep'ten), Kaan (Kaan'dan).

### 7.2 Otomatik puanlama

Model cevapları elle düzeltilmez; ham hâlleriyle `data/responses/` altında saklanır.
Puanlama ayrı bir dosyaya yazılır. Kural tam deneyden önce tanımlanır ve testlerle sınanır:

1. Cevap küçük harfe çevrilir. Türkçede önce `İ → i` ve `I → ı` değiştirilir, sonra
   `lower()` uygulanır (İngilizcede bu değiştirme yapılmaz).
2. Noktalama işaretleri boşluğa çevrilir, fazla boşluklar silinir.
3. Baştaki cevap satırı kelimesi ("cevap" / "answer") atılır.
4. Geriye kalan metin, metnin dilindeki üç etiketten **biriyle tam olarak aynıysa** cevap o
   etikettir (geçerli). Etiketin yanında başka bir kelime varsa (cümle, ipucu ya da soru
   tekrarı, iki etiket) cevap geçersizdir (`config.yaml` → `scoring.rule: only_label`).
5. **Geçersiz cevaplar toplamda kalır ve yanlış sayılır:**
   `correct = valid and parsed == gold`.

**Pilottan sonra değişti (Aşama 7):** Pilot 1'de etiket cevabın herhangi bir yerinde tam kelime
olarak aranıyordu (tam olarak bir etiket varsa geçerli). Bu kural ve Pilot 2'de denenen "etiket
başta" kuralı İngilizce ipucu tekrarlarını koşula göre farklı puanlıyordu ("After X arrived, Y
arrived." geçerli, "X arrived before Y." geçersiz). `only_label` tekrarları üç koşulda da aynı
biçimde geçersiz sayar. Ayrıntı: `reports/pilot.md`.

İngilizce metne Türkçe etiketle verilen cevap geçersizdir. İngilizce etiketler puanlamada
Türkçeye çevrilmez; doğru cevap metnin dilindedir.

### 7.3 Raporlanacaklar

- Her model × dil × koşul için doğru sayısı / toplam, doğruluk ve geçersiz cevap sayısı.
  Doğruluk = doğru / 50; geçersizler paydadan çıkarılmaz.
- Etiket dağılımı ve en sık etiket taban çizgisi: hep en sık etiketi yazan bir "model" 50
  vakada 17 doğru yapar (%34). Rastgele tahmin %33 eder.
- Koşulların eşleşik karşılaştırması: aynı 50 vaka üç koşulda da sorulduğu için A–B, A–C ve
  B–C çiftlerinde vaka vaka dört sayı (ikisinde de doğru, yalnız ilkinde, yalnız ikincisinde,
  ikisinde de yanlış). Farklar vaka sayısıyla yazılır; 1–2 vakalık farklar büyütülmez.
- Hata analizi: koşullar arasında cevabı değişen vakalar, tekrarlayan hata kategorileri ve
  örnekler.

### 7.4 Pilot ve dondurma

Pilot (10 vaka, iki model) programı, promptları, model erişimini, puanlamayı ve süreyi
denemek içindir; pilot sonuçları bulgu değildir. Pilotta yalnızca bozuk bir şey düzeltilir;
pilot sonuçlarına bakarak koşul ya da vaka kuralı seçilmez. Pilottan sonra vaka üreten kod,
şablonlar, promptlar ve model ayarları dondurulur (git etiketi `deney-dondur`). Tam deneyde
vaka silinmez, değiştirilmez ve yeniden çalıştırma yapılmaz. Bu plan hocaya gösterilmeden tam
deneye geçilmez.

*Kaynak: Proje Kararları §1 ve §2; Aşama Rehberi Bölüm A, Aşama 3, 5, 7, 8 ve 9; ortak kota ve
gereksiz ipucu kuralı: Aşama 3 raporu (`reports/asama-03.md`).*

## 8. Boş sonuç tablosu

Hücreler tam deneyden (Aşama 9) sonra doldurulacaktır. Her satırda toplam 50 vakadır.

| model | lang | condition | n_total | n_correct | accuracy | n_invalid |
|---|---|---|---|---|---|---|
| kumru | tr | A | | | | |
| kumru | tr | B | | | | |
| kumru | tr | C | | | | |
| kumru | en | A | | | | |
| kumru | en | B | | | | |
| kumru | en | C | | | | |
| qwen7b | tr | A | | | | |
| qwen7b | tr | B | | | | |
| qwen7b | tr | C | | | | |
| qwen7b | en | A | | | | |
| qwen7b | en | B | | | | |
| qwen7b | en | C | | | | |

*Kaynak: Aşama Rehberi Bölüm B (`reports/results.csv` biçimi) ve Aşama 9.*

## 9. Tam örnek

Bölüm 4'teki örnek vakanın 6 metni. Doğru cevap: Türkçe metinlerde **sonra**, İngilizce
metinlerde **after**. Sistem mesajı Bölüm 5'teki gibidir; aşağıda yalnızca kullanıcı mesajları
verilmiştir (Pilot 2'deki şablonla, `src/render.py` ile üretildi).

**TR-A** (`V001-tr-A`, gold: `sonra`)

> Burcu, Ali'den önce geldi. Ali, Cem'den önce geldi. Cem, Deniz'den önce geldi.
> Soru: Deniz, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
> Cevap:

**TR-B** (`V001-tr-B`, gold: `sonra`)

> Burcu geldikten sonra Ali geldi. Ali geldikten sonra Cem geldi. Cem geldikten sonra Deniz geldi.
> Soru: Deniz, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
> Cevap:

**TR-C** (`V001-tr-C`, gold: `sonra`)

> Ali gelmeden önce Burcu geldi. Cem gelmeden önce Ali geldi. Deniz gelmeden önce Cem geldi.
> Soru: Deniz, Ali'den önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez.
> Cevap:

**EN-A** (`V001-en-A`, gold: `after`)

> Burcu arrived before Ali. Ali arrived before Cem. Cem arrived before Deniz.
> Question: Did Deniz arrive before or after Ali? Do not repeat the question. Write only one of these: before, after, cannot be determined.
> Answer:

**EN-B** (`V001-en-B`, gold: `after`)

> After Burcu arrived, Ali arrived. After Ali arrived, Cem arrived. After Cem arrived, Deniz arrived.
> Question: Did Deniz arrive before or after Ali? Do not repeat the question. Write only one of these: before, after, cannot be determined.
> Answer:

**EN-C** (`V001-en-C`, gold: `after`)

> Before Ali arrived, Burcu arrived. Before Cem arrived, Ali arrived. Before Deniz arrived, Cem arrived.
> Question: Did Deniz arrive before or after Ali? Do not repeat the question. Write only one of these: before, after, cannot be determined.
> Answer:

**Neden "sonra"?** İpuçlarından tek bir sıra çıkar: Burcu → Ali → Cem → Deniz. Deniz bu
sıralamada Ali'den sonradır. Soru çifti (Deniz, Ali) ipuçlarında doğrudan geçmez; cevabı bulmak
için iki ipucu (Ali–Cem, Cem–Deniz) birleştirilmelidir.

*Kaynak: Aşama Rehberi Bölüm B (örnek kayıt) ve Aşama 4 (şablonlar; TR-C metninin ipucu ve soru
kısmı rehberdeki "Görmen gereken" metniyle aynıdır, talimat ekleri ve cevap satırı Aşama 7'de
eklendi).*

## 10. Kapsam ve sınırlılıklar

- Yalnızca "gelmek" fiili ve tek bir senaryo (laboratuvara geliş sırası) kullanılır; sonuçlar
  başka fiillere ya da metin türlerine doğrudan genellenemez.
- Üç yapı, Türkçedeki zaman ifadelerinin yalnızca bir kısmıdır ("-ince", "-ip" ve tarihli
  ifadeler kapsam dışı).
- İngilizce karşılıklar anlamca denktir, ancak biçimce birebir aynı değildir.
- İki küçük, açık ağırlıklı model test edilir; boyutları farklıdır (2B / 7B) ve çok dilli
  model 4-bit sıkıştırmayla çalışır. Büyük ticari modellerin sonuçları farklı olabilir.
- Türkçe model (Kumru-2B) pilotta biçim talimatına çoğunlukla uymadı (cümle, ipucu ya da soru
  tekrarı); bu bir bulgu olarak raporlanır.
- Olay sayısı, sunum sırası ve durum takibi gibi öteki zamansal değişkenler deneyin dışında
  tutulur.

*Kaynak: Proje Tanımı.*

## 11. Açık sorular

1. **Son teslim tarihi ve bonus puana dönüşüm:** Hocaya sorulacak (Proje Kararları §3,
   bekleyen karar 1).
2. **Planın hocaya gösterilme biçimi:** E-posta mı, derste mi? (Proje Kararları §3, bekleyen
   karar 2).
3. ~~**Qwen2.5-3B mi, Qwen2.5-7B (4-bit) mi?**~~ **Karar verildi (Aşama 7):** Qwen2.5-7B, 4-bit
   (Bölüm 6).
4. **Örnek vaka ile tam setteki V001:** Bölüm 4 ve 9'daki örnek, Aşama Rehberi'ndeki örnek
   kayıttır. Tam setin `V001` kimlikli vakası `seed: 42` ile üretileceği için bundan farklı
   olabilir. Plandaki örnek, biçimi göstermek içindir.
5. **Metin şablonları henüz kodlanmadı:** Bölüm 5 ve 9'daki metinler Aşama Rehberi'ndeki
   şablon tablosundan yazıldı. Aşama 4'te üretilen metinler bunlardan farklı çıkarsa plan
   güncellenecek.
6. **Revision kodları:** Modellerin 40 karakterlik revision kodları Aşama 6'da belirlenecek
   ve `config.yaml`'a yazılacak.
7. ~~**Sayısal hassasiyet:**~~ **Karar verildi (Aşama 7):** Pilot 3'te Kumru float32 ile
   denendi; 60 cevabın hiçbiri değişmedi. Deney `float16` ile yapılır.
8. **Başlık sayısı:** Rehber "hocanın 8 başlığı" diyor ve 9 kalem sayıyor; "grup" ile
   "proje ve çalışma başlığı" tek başlıkta (Bölüm 1) birleştirildi.

## 12. Değişiklik kaydı

Plan hocaya gösterildikten sonra yapılan her değişiklik, tarihi ve nedeniyle buraya eklenir.

| Tarih | Değişiklik | Neden / Kaynak |
|---|---|---|
| | | |
