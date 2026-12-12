# Aynı Sıra, Farklı Yapı: Türkçe Zaman Yapılarında LLM Akıl Yürütmesi

SEC 401.2 Yapay Zeka (ALKÜ Bilgisayar Mühendisliği) · Proje 2: Zamansal akıl yürütme (LLM)

**Grup:** Miray, Aleyna

**Video:** _(YouTube "liste dışı" linki eklenecek)_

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
düşüyor; İngilizcede böyle bir düşüş yok (34, 30, 37). Türkçedeki düşüş, modelin zarf-fiil
yapılarında neredeyse her soruya "önce" yazmasından geliyor; Kumru-2B ise Türkçede yalnızca
"önce" yazıyor ve İngilizce cevaplarının hiçbiri geçerli değil.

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

_(Miray yazacak: vaka kuralları, cevap programı, üç koşul ve örnek tablo, pilot ve dondurma,
denklik kontrolü.)_

## Modeller, promptlar, ayarlar ve puanlama

_(Miray yazacak: model tablosu, sistem mesajı ve soru şablonu, üretim ayarları, puanlama
kuralı.)_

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

_(Miray yazacak: kategori tablosu, değişen vakalar, örnekler, hipotezlerin durumu.)_

## İyileştirme çalışması

_(Miray yazacak: `reports/improvement.md`'den kısaltılmış hâli.)_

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

_(Miray ve Aleyna yazacak.)_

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
| `06_results.ipynb` | Puanlama, sonuç tabloları, Şekil 1 | `data/scored/`, `reports/*.csv`, `figures/` |
| `07_errors.ipynb` | Hata kategorileri, değişen vakalar, Şekil 2 | `reports/errors.*`, `reports/flips.csv` |
| `08_improvement.ipynb` | İyileştirme metinleri ve karşılaştırma | `reports/improvement.*` |

Model cevapları repoda olduğu için 01–03 ve 05–08 Colab'a gitmeden bilgisayarda yeniden
çalıştırılabilir. Aynı seed ile vaka ve metin dosyaları bayt bayt aynı çıkar.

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
