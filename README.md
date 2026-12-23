# Aynı Sıra, Farklı Yapı: Türkçe Zaman Yapılarında LLM Akıl Yürütmesi

SEC 401.2 Yapay Zeka (ALKÜ Bilgisayar Mühendisliği) · Proje 2: Zamansal akıl yürütme (LLM)

**Grup:** Miray, Aleyna

**Video:** _(YouTube "liste dışı" linki eklenecek)_

**Sunum:** [presentation/index.html](presentation/index.html). GitHub bu dosyayı kod olarak gösterir; sunumu görmek için repoyu indirip dosyayı tarayıcıda açın (← → ile ilerleyin, N konuşma notları).

---

## Özet ve araştırma sorusu

**Araştırma sorusu:** Aynı zaman ilişkisi farklı Türkçe yapılarla ifade edildiğinde dil
modellerinin doğruluğu değişir mi?

Birkaç kişinin laboratuvara geliş sırasını ipuçlarıyla verip iki kişi arasındaki sırayı sorduk
(cevap: önce, sonra ya da belirlenemez). Aynı 50 vakanın ipuçlarını üç yapıyla ("-den önce",
"-dikten sonra", "-meden önce") ve İngilizce karşılıklarıyla yazdık; doğru cevapları bütün
sıralamaları deneyen bir program üretti. İki açık modeli (Kumru-2B ve Qwen2.5-7B-Instruct)
300 metinde çalıştırıp cevapları otomatik puanladık. Qwen-7B'nin Türkçe doğruluğu "-den önce"
koşulunda 33/50 iken "-dikten sonra" koşulunda 21/50'ye, "-meden önce" koşulunda 17/50'ye
düşüyor; İngilizcede böyle bir düşüş yok (34, 30, 37). Türkçedeki düşüş, yapıyı ters okumaktan
çok zarf-fiil yapılarında "önce" etiketine çökme gibi görünüyor: model bu iki koşulda neredeyse
her soruya "önce" yazıyor. Kumru-2B ise geçerli Türkçe cevaplarının hepsinde "önce" yazıyor ve
İngilizce cevaplarının hiçbiri geçerli değil.

## İlgili çalışmalar

- **StepGame** (Shi, Zhang ve Lipani, AAAI 2022): Metinde çok adımlı uzamsal akıl yürütmeyi
  ölçen, şablonlarla üretilmiş bir soru-cevap test seti; gereken adım sayısı arttıkça modellerin
  başarısı belirgin biçimde düşüyor. Yöntem örneğimiz: vakaları ve doğru cevapları programla
  üretmek, metni şablondan kurmak ve zorluğu kontrollü bir değişkenle artırmak. Biz uzam
  yerine zaman sırasını, adım sayısı yerine dil bilgisi yapısını değiştirdik.
- **TimeRes** (Demir, Atlamaz ve Üsküdarlı, EACL 2026 Öğrenci Araştırma Çalıştayı): LLM'lerin
  Türkçede zamansal anlamasını ölçen bir test seti; Reichenbach'ın zaman noktalarını ve
  aktarılan sözü tarih hesabıyla sınıyor. Bizim çalışmamız tarihler yerine olaylar arasındaki
  göreli sıraya ve bu sırayı anlatan ek ve zarf-fiil yapılarına bakıyor.
- **Large Language Models Can Learn Temporal Reasoning** (Xiong ve ark., 2024): Modeli önce
  metni bir zaman grafiğine çevirmeye, sonra bu grafik üzerinde düşünce zinciriyle akıl
  yürütmeye eğiten bir yaklaşım (TG-LLM); eğitim için sentetik bir veri seti (TGQA) kuruyor.
- **Narrative-of-Thought** (Zhang, Beauchamp ve Wang, Findings of EMNLP 2024): Eğitim
  gerektirmeyen bir prompt yöntemi; olayları önce Python sınıfına çevirip zamanca sıralı bir
  anlatı yazdırıyor, sonra zaman grafiğini ürettiriyor. Son iki çalışmadaki "önce ara temsil,
  sonra cevap" fikri, iyileştirme çalışmamızda (modelden önce geliş sırasını yazmasını
  istemek) denediğimiz yöntemin çıkış noktası.

## Test seti ve yöntem

**Senaryo ve vakalar.** Her vakada 3–5 kişi bir laboratuvara sırayla geliyor. Program önce gizli
bir geliş sırası seçiyor, sonra bu sıradan "X, Y'den önce geldi" biçiminde 2–4 ipucu çıkarıyor;
ipuçları gizli sıradan geldiği için hiçbir zaman çelişmiyor. Vakalar şu kurallara uyuyor
(`src/generate.py`, `check_cases`):

- Her kişi en az bir ipucunda geçiyor.
- İpucu sayısı en az 2 ya da kişi sayısının 2 eksiği, hangisi büyükse o; en çok 4 ya da olası
  ikili sayısının bir eksiği, hangisi küçükse o. Buna göre 3 kişilik vakalarda tam 2 ipucu var.
- Sorulan iki kişi hiçbir ipucunda birlikte geçmiyor; cevap metinden doğrudan okunamıyor, çıkarım
  gerekiyor.
- Gereksiz ipucu yok: bir ipucu çıkarıldığında kalan ipuçları aynı sırayı yine veriyorsa aday
  reddediliyor.
- Kişi sayısı × etiket ortak kotası var; böylece kişi sayısı ile cevap birbirine bağlı kalmıyor.

Tam set 50 vaka (`seed: 42`), pilot seti 10 vaka (`pilot_seed: 7`); ikisi arasında ortak vaka yok.
Etiket dağılımı 17 önce / 17 sonra / 16 belirlenemez; kişi sayısı 16 / 17 / 17 (3 / 4 / 5 kişi);
ipucu sayısı 18 / 15 / 17 (2 / 3 / 4 ipucu) (`reports/asama-08.md`).

**Cevap programı.** Doğru cevabı ne biz ne de bir model veriyor; `src/solver.py` bulur. Program
kişilerin bütün sıralamalarını deniyor (5 kişide 5! = 120) ve ipuçlarına uyanları ayırıyor. Uyan
sıralamaların hepsinde soruda ilk geçen kişi öndeyse cevap "önce", hepsinde arkadaysa "sonra",
ikisi de görülüyorsa "belirlenemez". Örnek (V011): "Selin, Ece'den önce geldi. Selin, Ali'den önce
geldi." Soru: "Ece, Ali'den önce mi geldi, sonra mı?" Uyan iki sıralama var (Selin–Ece–Ali ve
Selin–Ali–Ece); Ece birinde Ali'den önce, ötekinde sonra. Cevap: belirlenemez.

**Üç koşul.** Vakalar aynı kalıyor, yalnızca ipucu cümlesinin kalıbı değişiyor; kişiler, ipuçlarının
sırası, soru, talimat ve sistem mesajı üç koşulda karakteri karakterine aynı (`config.yaml` →
`prompts`). Örnek, V002 (cevap: sonra; soru: "Zeynep, Ece'den önce mi geldi, sonra mı?"):

| Koşul | Türkçe | İngilizce |
|---|---|---|
| A: -den önce | Ece, Kaan'dan önce geldi. Kaan, Zeynep'ten önce geldi. | Ece arrived before Kaan. Kaan arrived before Zeynep. |
| B: -dikten sonra | Ece geldikten sonra Kaan geldi. Kaan geldikten sonra Zeynep geldi. | After Ece arrived, Kaan arrived. After Kaan arrived, Zeynep arrived. |
| C: -meden önce | Kaan gelmeden önce Ece geldi. Zeynep gelmeden önce Kaan geldi. | Before Kaan arrived, Ece arrived. Before Zeynep arrived, Kaan arrived. |

A temel çizgi. B'de olaylar gerçekleştiği sırayla anılıyor ama cümlede "sonra" geçiyor. C'de sonra
gelen kişi cümlede önce anılıyor. 50 vaka × 2 dil × 3 koşul = 300 metin
(`data/prompts/full_prompts.jsonl`).

**Pilot ve dondurma.** Tam deneyden önce 10 pilot vakada (60 metin) üç pilot çalıştırdık
(`reports/pilot.md`):

- **Pilot 1** (Kumru-2B, Qwen2.5-3B): Kumru İngilizcede soruyu tekrar ediyordu, Qwen Türkçe
  metinlere İngilizce "after" yazıyordu ve Qwen-3B A koşulunda iki dilde de 10'da 4 ya da daha az
  doğru yaptı.
- **Pilot 2:** Talimata "Soruyu tekrar etme" ve Türkçede "Türkçe olarak" eklendi; mesajın son
  satırına "Cevap:" / "Answer:" kondu; Qwen2.5-7B (4-bit) denendi.
- **Pilot 3:** Türkçe model için Kumru float32 ile Turkcell-LLM-7b-v1 (4-bit) karşılaştırıldı.
  float32 Kumru'nun 60 cevabından hiçbirini değiştirmedi, Turkcell ölçütlerin hiçbirini geçmedi;
  Kumru float16 ile kaldı.

Kararlarda A/B/C arasındaki farklara bakılmadı. Yalnızca genel ölçütler kullanıldı: her dilde
geçersiz cevap oranı %20'nin altında mı, model üç etiketi de kullanıyor mu, A koşulunda her dilde
10'da en az 5 doğru var mı. Pilotlardan sonra ayarlar donduruldu (git etiketi `deney-dondur`) ve tam
set yalnızca dondurulmuş kodla üretildi. Etiketten sonra deneyi üreten ve puanlayan kod (generate,
render, solver, scoring, run_models) ve config.yaml'ın dondurulmuş bölümleri değişmedi; sonradan
yalnızca analiz modülleri (analysis, errors, improvement) ve iyileştirme çalışması için ayrı bir
improvement bölümü eklendi.

**Denklik kontrolü.** Her dil × koşul grubundan 10'ar metin (60 metin) karşı dildeki karşılığıyla
yan yana okundu; yarısını Miray, yarısını Aleyna okudu (`reports/denklik.csv`). Her metin için "doğal
mı?" ve "iki dil denk mi?" soruldu; 120 kararın hepsi "evet". İki not düştük, ikisi de bütün
metinlerde aynı ve anlamı etkilemiyor: Türkçe talimatta hitap karışık ("Soruyu tekrar etme" sen,
"yazın" siz); "Türkçe olarak" dil şartı yalnızca Türkçe talimatta var (pilottaki dil karışması
yüzünden bilerek eklendi).

## Modeller, promptlar, ayarlar ve puanlama

**Modeller.** Biri Türkçeye uyarlanmış, biri çok dilli iki açık modeli Hugging Face'ten sabit
revision ile yükledik (`config.yaml` → `models`):

| Kısa ad | Model | Tür | Boyut | Revision | Lisans | Yükleme |
|---|---|---|---|---|---|---|
| Kumru-2B | `vngrs/Kumru-2B` | Türkçe uyarlanmış | 2B | `0b3cf37f657ef4013bdc99598545f5d317bd7397` | Apache-2.0 | float16 |
| Qwen-7B | `Qwen/Qwen2.5-7B-Instruct` | Çok dilli | 7B | `a09a35458c702b33eeacc393d103063234e8bc28` | Apache-2.0 | 4-bit (NF4), hesaplama float16 |

İki model arasındaki boyut farkı büyük (2B / 7B). Qwen-7B float16 ile T4'e sığmadığı için 4-bit
yüklendi. Modeller karşılaştırılırken bu iki fark akılda tutulmalı.

**Prompt.** Kullanıcı mesajı üç satır: ipuçları, soru satırı, cevap satırı. `{Q1}`, `{Q2}` sorulan
kişiler; `{Q2_den}` ayrılma hâli.

| | Türkçe | İngilizce |
|---|---|---|
| Sistem | Sen mantık sorularını yanıtlayan bir asistansın. Yalnızca istenen kelimeyi yaz. | You are an assistant that answers logic questions. Write only the requested word. |
| Soru | Soru: {Q1}, {Q2_den} önce mi geldi, sonra mı? Soruyu tekrar etme. Yalnızca şu kelimelerden birini Türkçe olarak yazın: önce, sonra, belirlenemez. | Question: Did {Q1} arrive before or after {Q2}? Do not repeat the question. Write only one of these: before, after, cannot be determined. |
| Cevap satırı | Cevap: | Answer: |

**Ayarlar.** Greedy çözümleme (`do_sample: false`), `max_new_tokens: 20`, `repetition_penalty: 1.0`
(Qwen'in kendi ayarındaki 1,05 kapatıldı; iki model aynı koşulda çalışsın diye). Google Colab, Tesla
T4. Sürümler: Python 3.13.16, torch 2.14.1+cu130, transformers 5.24.1, accelerate 1.16.0,
huggingface_hub 1.33.0, bitsandbytes 0.50.2 (`requirements-colab.txt`). Belirlenimcilik kontrolü:
her modelde ilk 5 metin ikinci kez çalıştırıldı, hiçbir cevap değişmedi (`reports/asama-08.md`).

**Puanlama** (`src/scoring.py`, kural `only_label`). Bir cevap, baştaki "Cevap:" / "Answer:",
noktalama ve boşluk atıldıktan sonra yalnızca bir etiketse geçerlidir. Büyük-küçük harf önemsiz
(Türkçede "İ → i" ve "I → ı" ayrıca çevriliyor); metin önce Unicode NFC'ye getiriliyor, böylece iki
parça hâlinde gelen "ö" da tanınıyor. Geçersiz cevaplar yanlış sayılıyor ve paydadan çıkarılmıyor
(doğruluk = doğru / 50).

Kural pilotta iki kez değişti. İlk kural (cevapta tek bir etiket) Kumru'nun soruyu tekrar eden
cümlelerini ("Did X arrive before Y?") geçerli sayıyordu. Pilot 2'de etiketin ilk kelime olması şartı
eklendi; bu kez İngilizce ipucu tekrarları koşula göre farklı puanlandı: B ve C kalıpları etiketle
başladığı için ("After X arrived, …", "Before Y arrived, …") geçerli, A kalıbındakiler ("X arrived
before Y.") geçersiz sayılıyordu. Bu, yapı farkı olmayan yerde koşullar arasında yapay bir fark
yaratıyordu. `only_label` bu tekrarların üçünü de geçersiz sayıyor ve talimattaki "yalnızca bir
kelime" şartıyla uyumlu.

## Sonuçlar

Doğruluk = doğru / 50. Bir cevap, "Cevap:"/"Answer:", noktalama ve boşluk dışında yalnızca bir
etiketten oluşuyorsa geçerlidir; geçersiz cevaplar paydadan çıkarılmaz ve yanlış sayılır.
Kaynak: `reports/results.csv`.

| Model | Dil | A: -den önce | B: -dikten sonra | C: -meden önce | Geçersiz (A / B / C) |
|---|---|---|---|---|---|
| Kumru-2B | TR | 16/50 (%32) | 14/50 (%28) | 15/50 (%30) | 3 / 11 / 3 |
| Kumru-2B | EN | 0/50 (%0) | 0/50 (%0) | 0/50 (%0) | 50 / 50 / 50 |
| Qwen-7B | TR | 33/50 (%66) | 21/50 (%42) | 17/50 (%34) | 0 / 0 / 0 |
| Qwen-7B | EN | 34/50 (%68) | 30/50 (%60) | 37/50 (%74) | 0 / 0 / 0 |

**Etiket dağılımı ve taban çizgisi.** 50 vakanın doğru cevabı 17 "önce", 17 "sonra" ve 16
"belirlenemez"; her model, dil ve koşulda aynı (`reports/label_distribution.csv`). Hep en sık
etiketi yazan bir model 17/50 (%34) doğru yapar; rastgele tahmin %33 eder.

![Model, dil ve koşula göre doğruluk](figures/fig1_dogruluk.png)

_Şekil 1. Doğruluk (doğru / 50); kesikli çizgi en sık etiket taban çizgisi (%34)._

**Eşleşik karşılaştırma.** Aynı 50 vaka üç koşulda da sorulduğu için koşullar vaka vaka
karşılaştırıldı (`reports/paired.csv`):

| Model | Dil | Çift | İkisinde doğru | Yalnız ilkinde | Yalnız ikincisinde | İkisinde yanlış |
|---|---|---|---|---|---|---|
| Kumru-2B | TR | A–B | 14 | 2 | 0 | 34 |
| Kumru-2B | TR | A–C | 14 | 2 | 1 | 33 |
| Kumru-2B | TR | B–C | 13 | 1 | 2 | 34 |
| Qwen-7B | TR | A–B | 20 | 13 | 1 | 16 |
| Qwen-7B | TR | A–C | 16 | 17 | 1 | 16 |
| Qwen-7B | TR | B–C | 17 | 4 | 0 | 29 |
| Qwen-7B | EN | A–B | 24 | 10 | 6 | 10 |
| Qwen-7B | EN | A–C | 28 | 6 | 9 | 7 |
| Qwen-7B | EN | B–C | 24 | 6 | 13 | 7 |

Kumru-2B'nin İngilizce çiftlerinde 50 vakanın hepsi iki koşulda da yanlış.

Qwen-7B'de Türkçe A ile C arasındaki 16 vakalık fark tek yönlü: 17 vaka yalnız A'da doğru,
yalnız 1 vaka yalnız C'de doğru. İngilizcede değişim iki yönde de var (A–C: 6'ya 9). Kumru'nun
Türkçe koşulları arasındaki farklar 1–2 vaka.

## Hata analizi

Her yanlış cevabı tek bir kategoriye koyduk (`src/errors.py`; kurallar `reports/asama-10.md`'de):

| Kategori | Kural |
|---|---|
| Ters çevirme | Doğru cevap önce/sonra, model tersini yazmış |
| Tahmin yürütme | Doğru cevap belirlenemez, model önce ya da sonra yazmış |
| Aşırı temkin | Doğru cevap önce/sonra, model belirlenemez yazmış |
| Geçersiz | Puanlama etiketi bulamamış |

**Kategori sayıları, Qwen-7B** (her satır 50 metin; `reports/errors.csv`):

| Dil | Koşul | Doğru | Ters çevirme | Tahmin yürütme | Aşırı temkin | Geçersiz |
|---|---|---|---|---|---|---|
| TR | A | 33 | 4 | 11 | 2 | 0 |
| TR | B | 21 | 15 | 14 | 0 | 0 |
| TR | C | 17 | 16 | 16 | 1 | 0 |
| EN | A | 34 | 6 | 9 | 1 | 0 |
| EN | B | 30 | 2 | 7 | 11 | 0 |
| EN | C | 37 | 3 | 10 | 0 | 0 |

Kumru-2B'nin Türkçe yanlışları koşuldan bağımsız olarak ters çevirme (17 / 14 / 17) ve tahmin
yürütmeden (14 / 11 / 15) oluşuyor; İngilizcedeki 150 cevabının hepsi geçersiz (çoğunlukla bir ipucu
cümlesini ya da soruyu tekrar ediyor). Tam tablo: `reports/errors.md`.

![Model, dil ve koşula göre hata kategorileri](figures/fig2_hatalar.png)

_Şekil 2. Yanlış cevapların kategorilere dağılımı (50 metinde)._

**"Önce"ye çökme.** Qwen'in Türkçe doğruluk düşüşünde ters çevirmenin payı büyük (A 4, B 15, C 16).
Ancak bu ters çevirmelerin hepsi aynı yönde: doğru cevap "sonra" iken model "önce" yazmış; ters yönde
hiç yok. İngilizcede iki yön de var (before → after 6, after → before 5). Modelin yazdığı etiketler
deseni açıkça gösteriyor (`reports/answer_labels.csv`): Qwen Türkçede 50 cevabın A'da 27'sinde, B'de
46'sında, C'de 48'inde "önce" yazıyor (İngilizcede 15, 17, 27). Kumru geçerli Türkçe cevaplarının
hepsinde (133/133) "önce" yazıyor. Yapıyı ters okuyan bir modelin iki yönde de hata yapması
beklenirdi; görülen desen iki zarf-fiil yapısında "önce" etiketine çökmeye benziyor. B cümlelerinde
"sonra" kelimesi geçtiği hâlde model "önce" yazıyor, yani yalnızca cümledeki kelimeyi kopyalamıyor.

**Değişen vakalar** (`reports/flips.csv`). Qwen Türkçede 17 vaka A'da doğru, C'de yanlış; tersi
yalnızca 1 vaka. İngilizcede değişim iki yönde de var (A✓ C✗ 6, A✗ C✓ 9). Kumru'nun Türkçe koşulları
arasındaki fark 1–2 vaka.

**Örnekler** (her kategoriden biri; `reports/errors.md`'deki seed 42 örneklerinden):

| Kategori | Metin | Model | Doğru cevap | Modelin cevabı |
|---|---|---|---|---|
| Doğru | V024-tr-A: "Kaan, Umut'tan önce geldi. Umut, Ece'den önce geldi." Soru: Kaan, Ece'den önce mi geldi, sonra mı? | Kumru-2B | önce | önce |
| Ters çevirme | V005-tr-A: "Deniz, Ece'den önce geldi. Ece, Zeynep'ten önce geldi." Soru: Zeynep, Deniz'den önce mi geldi, sonra mı? | Kumru-2B | sonra | önce |
| Tahmin yürütme | V003-tr-C: "Kaan gelmeden önce Cem geldi. Kaan gelmeden önce Selin geldi." Soru: Cem, Selin'den önce mi geldi, sonra mı? | Kumru-2B | belirlenemez | önce |
| Aşırı temkin | V002-en-B: "After Ece arrived, Kaan arrived. After Kaan arrived, Zeynep arrived." Question: Did Zeynep arrive before or after Ece? | Qwen-7B | after | cannot be determined |
| Geçersiz | V002-en-B (aynı metin) | Kumru-2B | after | After Ece arrived, Kaan arrived. |

**Hipotezler** (gerekçeler `reports/errors.md`'de):

| | Hipotez | Durum | Kısa gerekçe |
|---|---|---|---|
| H1 | Türkçede doğruluk A'da en yüksek, C'de en düşük | Qwen-7B'de destekleniyor; Kumru-2B'de desteklenmiyor | Qwen TR 33 / 21 / 17; düşüş "önce"ye çökmeyle birlikte görülüyor. Kumru 16 / 14 / 15, üçü de taban çizgisinin (17/50) altında |
| H2 | Koşullar arası fark Türkçede İngilizceden büyük | Qwen-7B'de destekleniyor; Kumru-2B'de test edilemiyor | Qwen TR'de A→C 16 vaka düşüş, EN'de 3 vaka artış (34 → 37). Kumru'nun İngilizce cevaplarının hepsi geçersiz |
| H3 | Türkçe uyarlanmış model yapılar arasında daha az fark gösterir | Test edilemiyor | Kumru'nun küçük farkı her koşulda "önce" yazmasından geliyor (133/133); İngilizcede geçerli cevabı yok; boyut farkı büyük |
| H4 | "Belirlenemez" vakalarında modeller sık tahmin yürütür | Destekleniyor | Qwen 96 cevabın 67'sinde, Kumru Türkçede 48 cevabın 40'ında önce/sonra yazıyor; en sık hata kategorisi (107 cevap) |

## İyileştirme çalışması

**Ne denendi, neden?** Hata analizinde Qwen-7B'nin Türkçe B ve C koşullarında "önce" etiketine
çöktüğünü gördük. İlgili çalışmalardaki "önce ara temsil, sonra cevap" fikrinden yola çıkarak
modelden cevaptan önce kişilerin geliş sırasını yazmasını istedik. Aynı 300 metin kullanıldı;
yalnızca talimat değişti: "Önce kişilerin geliş sırasını yaz; sırası bilinmeyenleri belirt. Son
satıra yalnızca cevabı Türkçe olarak yaz: önce, sonra ya da belirlenemez." Sistem mesajındaki
"Yalnızca istenen kelimeyi yaz." cümlesi yeni talimatla çeliştiği için çıkarıldı, `max_new_tokens`
150 oldu ve ana deneyin puanlama kuralı cevabın son satırına uygulandı (`reports/asama-11.md`,
`reports/improvement.md`).

**Sonuç: iyileşme olmadı.** Qwen-7B'nin doğruluğu altı grubun hepsinde düştü
(`reports/improvement.csv`):

| Dil | Koşul | Eski doğru | Yeni doğru | Fark |
|---|---|---|---|---|
| TR | A | 33 | 18 | −15 |
| TR | B | 21 | 7 | −14 |
| TR | C | 17 | 15 | −2 |
| EN | A | 34 | 23 | −11 |
| EN | B | 30 | 9 | −21 |
| EN | C | 37 | 14 | −23 |

**Düşüşün kaynağı iki dilde farklı.** Qwen'in 300 cevabının 138'i geçersiz (ana deneyde 0).
İngilizcede 94 geçersizin 70'inde model açıklama yazarken 150 token sınırında kesilmiş ve son satıra
ulaşamamış; Türkçede 44 geçersizin 42'sinde son satır etiket yerine bir cümle. Yalnızca eski
çalıştırmada doğru olan vakalarda yeni cevap İngilizcede 63'te 57 kez, Türkçede 37'de yalnızca 17
kez geçersiz. Yani İngilizcedeki düşüş büyük ölçüde biçim sorunlarından, Türkçedeki düşüşün yarıdan
fazlası ise geçerli ama yanlış cevaplardan geliyor. Türkçedeki "önce" eğilimi geçerli cevaplarda
sürüyor: B'de 28 geçerli cevabın 20'si, C'de 38'in 31'i "önce" (`reports/improvement_labels.csv`).
Kumru'nun davranışı değişmedi: sırayı yazmadı, geçerli Türkçe cevaplarının hepsi yine "önce"
(139/139), İngilizce cevaplarının hepsi yine geçersiz.

**Sınırlılıklar.** Talimat ve sistem mesajı birlikte değişti; fark ikisinin toplam etkisi. 150 token
İngilizce açıklamalar için kısa kaldı; sonucu gördükten sonra ayarı değiştirmedik, çünkü bu yalnızca
iyi çıkan sonucu raporlama riski taşırdı. Kesilme, token sayısı yerine cümlenin yarıda bitmesine
bakan yaklaşık bir kuralla bulundu.

## Sonuç, sınırlılıklar ve kaynaklar

**Ana bulgu.** Aynı zaman ilişkisi farklı Türkçe yapılarla ifade edildiğinde Qwen-7B'nin
doğruluğu değişiyor: Türkçede "-den önce" koşulunda 33/50, "-dikten sonra" koşulunda 21/50,
"-meden önce" koşulunda 17/50; İngilizce karşılıklarda ise koşullar arasında aynı yönde bir
düşüş yok (34, 30, 37). Bu, H1 ve H2'yi Qwen-7B için destekliyor (`reports/errors.md`).
Ancak düşüşün kaynağı yapıyı ters okumak değil, Türkçe zarf-fiil yapılarında "önce" etiketine
çökme gibi görünüyor: Qwen-7B Türkçede "önce" cevabını A'da 50 metnin 27'sinde, B'de 46'sında,
C'de 48'inde yazıyor; Türkçedeki ters çevirmelerin hepsi "sonra → önce" yönünde
(`reports/answer_labels.csv`). "-meden önce" koşulundaki 17/50, hep "önce" yazan bir modelin
skoruna eşit. Kumru-2B geçerli Türkçe cevaplarının hepsinde "önce" yazıyor ve İngilizcede hiç
geçerli cevap vermiyor; bu yüzden Türkçe uyarlanmış model ile çok dilli modeli karşılaştıran
H3 test edilemedi. "Belirlenemez" vakalarında modeller sık sık tahmin yürütüyor (H4): Qwen-7B
96 cevabın 67'sinde, Kumru-2B Türkçede 48 cevabın 40'ında önce ya da sonra yazıyor. Modelden
önce geliş sırasını yazmasını istemek sonucu iyileştirmedi; Qwen-7B'nin doğruluğu altı grubun
hepsinde düştü (`reports/improvement.csv`).

**Sınırlılıklar.**

- **Tek fiil, tek senaryo:** Yalnızca "gelmek" fiili ve laboratuvara geliş senaryosu
  kullanıldı; sonuçlar başka fiillere ya da metin türlerine doğrudan genellenemez.
- **Üç yapı:** "-den önce", "-dikten sonra" ve "-meden önce" Türkçedeki zaman ifadelerinin
  yalnızca bir kısmı ("-ince", "-ip" ve tarihli ifadeler kapsam dışı). İngilizce karşılıklar
  anlamca denk, ama biçimce birebir aynı değil.
- **50 vaka:** Her model, dil ve koşulda 50 metin var; farklar vaka sayısıyla verildi,
  istatistiksel anlamlılık testi yapılmadı. 1–2 vakalık farklar yorumlanmadı.
- **İki küçük model:** Modeller açık ağırlıklı ve küçük; boyutları farklı (2B / 7B) ve Qwen-7B
  T4 GPU'ya sığsın diye 4-bit sıkıştırmayla çalıştı. Planlanan Qwen2.5-3B pilotta A koşulunda
  çok düşük kaldığı için yerine 7B geçti (`reports/pilot.md`). Büyük ticari modellerin
  sonuçları farklı olabilir.
- **Biçim kuralı:** Puanlama yalnızca tek başına yazılmış etiketi kabul ediyor (önünde
  "Cevap:"/"Answer:" olabilir); cümleyle verilen ya da soruyu tekrar eden cevaplar geçersiz.
  Kumru-2B'nin İngilizce cevaplarının hepsi bu yüzden geçersiz sayıldı; bu sonuç modelin akıl
  yürütmesinden çok talimata uymamasını gösteriyor.
- **Tek çalıştırma:** Greedy çözümlemeyle her metin bir kez çalıştırıldı; başka çözümleme
  ayarları ya da prompt biçimleri denenmedi. İyileştirme çalışmasında 150 token sınırı
  İngilizce açıklamalar için kısa kaldı ve ayar sonuç görüldükten sonra değiştirilmedi.

**Kaynaklar.**

1. Shi, Z., Zhang, Q. ve Lipani, A. (2022). StepGame: A New Benchmark for Robust Multi-Hop
   Spatial Reasoning in Texts. _AAAI 2022_, 36, 11321–11329.
   <https://arxiv.org/abs/2204.08292>
2. Demir, H. Y., Atlamaz, Ü. ve Üsküdarlı, S. (2026). TimeRes: A Turkish Benchmark For
   Evaluating Temporal Understanding of Large Language Models. _EACL 2026 Student Research
   Workshop_. <https://aclanthology.org/2026.eacl-srw.67>
3. Xiong, S. ve ark. (2024). Large Language Models Can Learn Temporal Reasoning.
   <https://arxiv.org/abs/2401.06853>
4. Zhang, X. F., Beauchamp, N. ve Wang, L. (2024). Narrative-of-Thought: Improving Temporal
   Reasoning of Large Language Models via Recounted Narratives. _Findings of EMNLP 2024_.
   <https://aclanthology.org/2024.findings-emnlp.963>

## Yapay zekâ kullanım beyanı

Bu projede Claude'u (sohbet arayüzü ve Claude Code) kullandık: belge taslakları (plan, aşama raporları, README, sunum), `src/` kodunun, testlerin ve notebook'ların büyük kısmı, ilgili çalışmaların bulunup özetlenmesi ve incelemelerde sayıların veri dosyalarından yeniden hesaplanması.

Tasarım kararlarını (yapılar, modeller, puanlama kuralı, pilot ölçütleri, dondurma) biz verdik. Denklik kontrolünü biz yaptık, modelleri Colab'da kendimiz çalıştırdık; ham cevaplar düzenlenmeden repoda. Her aşamayı öteki üye inceledi ve merge kararını biz verdik. Yapay zekânın hataları bu incelemelerde düzeltildi: örneğin Türkçedeki düşüşün ilk yorumu "yapıyı ters okuma" idi; Aleyna'nın incelemesinde ters çevirmelerin hep sonra → önce yönünde olduğu görülünce yorum "önce" etiketine çökme olarak değiştirildi.

## Yeniden üretme

**Kurulum (bilgisayarda, Python 3.13).**

```bash
git clone https://github.com/aleynabagci/turkish-temporal-constructions-llm.git
cd turkish-temporal-constructions-llm
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1   ·   macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
pytest
```

Bütün ayarlar (seed, isimler, etiketler, kotalar, şablonlar, modeller, üretim ve puanlama)
`config.yaml`'dadır; kod sabit değer içermez. Deneyin dondurulduğu sürüm git etiketi
`deney-dondur`'dur.

**Notebook sırası.** İşi yapan kod `src/` içindedir; notebook'lar yalnızca çağırır ve gösterir.

| Notebook | Ne yapar? | Çıktı |
|---|---|---|
| `01_cases.ipynb` | Pilot ve tam set vakalarını üretir, cevap programıyla doğrular | `data/cases/` |
| `02_render.ipynb` | Vakalardan TR ve EN metinleri (A, B, C) yazar | `data/prompts/` |
| `03_scoring.ipynb` | Puanlama kuralını elle yazılmış örneklerle sınar | – |
| `04_run_models_colab.ipynb` | Modelleri çalıştırır (yalnızca Colab) | `data/responses/` |
| `05_pilot.ipynb` | Pilot cevaplarını puanlar ve okur (rapor: `reports/pilot.md`) | – |
| `06_results.ipynb` | Puanlama, sonuç tabloları, Şekil 1 | `data/scored/full_scored.jsonl`, `reports/results.csv`, `reports/label_distribution.csv`, `reports/paired.csv`, `figures/fig1_dogruluk.png` |
| `07_errors.ipynb` | Hata kategorileri, değişen vakalar, yazılan etiketler, Şekil 2 | `reports/errors.csv`, `reports/flips.csv`, `reports/answer_labels.csv`, `figures/fig2_hatalar.png` |
| `08_improvement.ipynb` | İyileştirme metinleri, son satırdan puanlama, karşılaştırma | `data/prompts/improve_prompts.jsonl`, `data/scored/improve_scored.jsonl`, `reports/improvement.csv`, `reports/improvement_labels.csv` |

Yorumlar (`reports/errors.md`, `reports/improvement.md`) notebook çıktısı değildir; tablolara
bakılarak elle yazılmıştır. Model cevapları repoda olduğu için 01–03 ve 05–08 Colab'a gitmeden
bilgisayarda yeniden çalıştırılabilir. Aynı seed ile vaka ve metin dosyaları bayt bayt aynı çıkar.

**Colab adımları (modelleri yeniden çalıştırmak için).**

1. Colab'da "Dosya → Not defteri aç → GitHub" bölümüne repo adresini yazıp
   `notebooks/04_run_models_colab.ipynb`'yi açın.
2. "Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU" seçin.
3. Ayar hücresinde `BRANCH = "main"`, `RUN = "full"`, `PROMPTS = "full"`,
   `MODELS = ["kumru", "qwen7b"]` olsun. İyileştirme çalışması için `IMPROVE = True`
   (çıktılarıyla kayıtlı hâli: `notebooks/04_run_models_colab_improve.ipynb`).
4. "Tümünü çalıştır." Repo public olduğu için token ya da şifre gerekmez. Modeller
   `config.yaml`'daki revision kodlarıyla, kütüphaneler `requirements-colab.txt`'teki
   sürümlerle yüklenir.
5. En sonda inen `full_kumru.jsonl` ve `full_qwen7b.jsonl` dosyalarını `data/responses/`
   altına koyun ve `06_results.ipynb`'den devam edin.
