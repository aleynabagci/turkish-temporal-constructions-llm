# Aşama 6 – Model çalıştırma (Colab)

**Yazan:** Aleyna · **Dal:** `asama-06-modeller` · **Pilot çalıştırması:** 7 Aralık 2026, Colab T4

## Ne yapıldı

- `config.yaml`: `models` (kısa ad, tam ad, 40 karakterlik revision kodu) ve `generation`
  (`max_new_tokens: 20`, `do_sample: false`, `repetition_penalty: 1.0`, `dtype: float16`, ara kayıt
  sıklığı, belirlenimcilik kontrolündeki metin sayısı, dosya adı kalıpları) bölümleri.
- `src/run_models.py`: `get_revision`, `load_model`, `generate_one`, `run_model` (Rehber'in
  dört fonksiyonu) ve `check_determinism`, `free_gpu_memory`, `gpu_name`, `library_versions`.
  torch ve transformers projede yalnızca bu dosyada içe aktarılıyor; notebook GPU adını,
  sürümleri ve bellek boşaltmayı bu fonksiyonlarla yapıyor.
- `notebooks/04_run_models_colab.ipynb`: repoyu indirme ve GPU kontrolü → ayarlar ve revision
  kodları → Kumru → Qwen → belirlenimcilik → kontrol → sürümler → dosyaları indirme.
- Pilot: 60 metin × 2 model. Cevaplar `data/responses/pilot_kumru.jsonl` ve
  `data/responses/pilot_qwen.jsonl` (60'ar satır), düzenlenmeden.
- `requirements-colab.txt`: Colab'daki sürümler.

| Model | Tam ad | Revision |
|---|---|---|
| `kumru` | `vngrs/Kumru-2B` | `0b3cf37f657ef4013bdc99598545f5d317bd7397` |
| `qwen` | `Qwen/Qwen2.5-3B-Instruct` | `aa8e72537993ba99e69dfaafa59ed015b17504d1` |

## Neden

Hoca model adının, sürümünün ve ayarların kaydedilmesini, cevapların düzenlenmeden saklanmasını
istiyor. Revision koduyla yükleme, deneyin ileride aynı ağırlıklarla tekrarlanmasını sağlar.
Greedy çözümlemede rastgelelik olmadığı için her metin bir kez çalıştırılır.

**`repetition_penalty: 1.0` (karar):** Qwen'in kendi `generation_config.json` dosyasında
`do_sample: true`, `temperature: 0.7`, `top_p: 0.8`, `top_k: 20` ve `repetition_penalty: 1.05`
var; Kumru'nun dosyasında bunların hiçbiri yok. `do_sample=False` örnekleme ayarlarını devre dışı
bırakır, ama `repetition_penalty` greedy'de de uygulanır. Açıkça verilmeseydi Kumru saf greedy,
Qwen "greedy + tekrar cezası" ile çalışacaktı. Proje Kararları "Modeller aynı koşulda
karşılaştırılır" dediği için iki modele de `repetition_penalty: 1.0` (ceza yok) verildi ve
örnekleme ayarları (`temperature`, `top_p`, `top_k`) açıkça boşaltıldı.

## Sonuçlar

| Kontrol (Rehber "Görmen gereken") | Sonuç |
|---|---|
| GPU | Tesla T4 |
| Revision kodları | İkisi de 40 karakter, `config.yaml`'da; her cevap satırında aynı |
| Satır sayısı | İki model için de 60; `prompt_id` kümesi ve sırası metin dosyasıyla aynı |
| Belirlenimcilik | İlk 5 metin ikinci kez çalıştırıldı; iki modelde de cevaplar birebir aynı |
| Cevaplar | Boş cevap 0; hiçbir cevap promptun başıyla (sistem mesajı) ya da tam soru satırıyla başlamıyor |
| Süre | Kumru 134 sn, Qwen 157 sn (model yükleme dahil); 300 metin için tahmin model başına ~11 ve ~13 dk |

Ek kontroller (yerelde):

- İndirilen dosyalarda metin alanları `pilot_prompts.jsonl` ile birebir aynı; alan sırası
  Bölüm B'deki gibi (`… gold, model, model_name, revision, raw_response, seconds, run_at`);
  kaçış dizisi yok, satır sonları LF.
- Colab'a gitmeden önce `run_model` sahte (taklit) torch/transformers modülleriyle 60 gerçek pilot
  metninde denendi: ara kayıt 50. satırda, yalnızca yeni token'lar çözülüyor, ham cevap
  temizlenmiyor, kaldığı yerden devam ediliyor, başka model/revision dosyasına devam reddediliyor.

**İlk gözlemler (puanlama ve yorum Aşama 7'de):**

| | Soruyu tekrar ederek başlayan cevap | En sık cevap |
|---|---|---|
| Kumru, TR | 0/30 | "önce" (20/60 genelinde) |
| Kumru, EN | **28/30** (ör. "Did Ali arrive before or after Zeynep? Write only one of these") | – |
| Qwen, TR | 0/30 | "belirlenemez" (17) |
| Qwen, EN | 0/30 | "after" (29/60 genelinde) |

## Değişen dosyalar

- `config.yaml` (yalnızca `models` ve `generation` bölümleri eklendi)
- `src/run_models.py` (yeni)
- `notebooks/04_run_models_colab.ipynb` (yeni; Colab'da çalıştırılıp çıktılarıyla indirildi)
- `requirements-colab.txt` (dolduruldu)
- `data/responses/pilot_kumru.jsonl`, `data/responses/pilot_qwen.jsonl` (yeni, ham)
- `reports/asama-06.md` (bu dosya)

## Sorunlar ve çözümleri

- **Kumru'nun İngilizce soruyu tekrar etmesi bir çözme hatası değil.** Aşama 7'nin karar
  tablosunda "Cevapta promptun kendisi var → Aşama 6'daki çözme hatası; düzelt" kuralı var. Bu
  durum o kurala girmiyor: çözme hatası olsaydı cevaplar promptun başıyla (sistem mesajı, sohbet
  şablonu) başlardı ve Türkçe metinlerde de görülürdü. Oysa hiçbir cevap sistem mesajıyla
  başlamıyor, Kumru Türkçe metinlerde kısa cevap veriyor; İngilizcede soruyu kendisi yeniden
  yazıyor ve 20 token sınırında kesiliyor. Bu, modelin davranışıdır; ham cevap düzeltilmez.
  Ancak Kumru'nun 30 Türkçe cevabının 9'u tek etiket değil, cümledir: 6'sı soruyu cümleyle
  cevaplıyor (ör. "Ali, Zeynep'ten önce geldi."), 3'ü kendi istemindeki ipucu cümlesini birebir
  tekrar ediyor (ör. "Kaan gelmeden önce Zeynep geldi."); bunlar Aşama 7'de puanlamada ayrıca
  incelenmeli.
- **Tek GPU'da iki model:** Model her `run_model` çağrısının sonunda silinip GPU belleği
  boşaltılıyor; Kumru bitmeden Qwen yüklenmiyor.
- **Colab'dan GitHub'a gönderme yok:** Notebook "GitHub'a kopya kaydet" yetkisi istemeden
  çalıştırıldı; dosyalar indirilip yerel bilgisayardan dala eklendi (Kurulum belgesi).
- **Kumru tokenizer uyarısı:** Aşama 1'de görülen `clean_up_tokenization_spaces` uyarısı,
  çözmede bu ayar açıkça `False` verilerek önlendi.

## Açık sorular

1. **Kumru İngilizcede (Aşama 7 kararı):** Soruyu tekrar eden cevapların çoğu muhtemelen geçersiz
   sayılacak. Rehber'in kuralı: geçersiz cevap %20'den fazlaysa cevaplar okunur; cevap 20 token'da
   kesiliyorsa `max_new_tokens` artırılabilir. Bu karar pilotta ikimiz birlikte verilecek;
   Rehber'e göre "Kumru zayıf kalırsa değiştirilmez; bu da bir bulgudur."
2. **Qwen'in "after" eğilimi:** 60 cevabın 29'u "after". Aşama 7'nin "bir model neredeyse hep
   aynı etiketi yazıyor → not et" kuralı kapsamında bakılacak.
3. **`repetition_penalty: 1.0` kararı** Rehber'de açıkça yazmıyor; plan (Bölüm 6, üretim
   ayarları) hocaya gösterilmeden önce bu satır eklenebilir.
