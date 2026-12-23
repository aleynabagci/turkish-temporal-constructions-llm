# Aşama 8 – Tam deney (taslak)

**Dal:** `asama-08-tam-deney` · **Dondurulmuş sürüm:** git etiketi `deney-dondur` ·
**Notebooklar:** `notebooks/01_cases.ipynb`, `notebooks/02_render.ipynb` (sondaki "Tam set" bölümleri)

## Vakalar ve metinler

**Tarih:** 9 Aralık 2026 · **Seed:** 42 (`config.yaml` → `seed`)

- `git diff deney-dondur -- src config.yaml` boş: etiketten beri `src/` ve `config.yaml` değişmedi.
  Vakalar ve metinler yalnızca dondurulmuş fonksiyonlarla (`generate_cases`, `check_cases`,
  `render_all`) üretildi.
- Notebookların mevcut hücreleri yeniden çalıştırılmadı; "Tam set" bölümleri kendi kurulum hücresiyle
  başlar ve ayrı bir çekirdekte çalıştırıldı.

| Dosya | İçerik |
|---|---|
| `data/cases/full_cases.jsonl` | 50 vaka, `V001` … `V050` |
| `data/prompts/full_prompts.jsonl` | 300 metin (50 vaka × 2 dil × 3 koşul), `V001-tr-A` … `V050-en-C` |
| `reports/denklik.csv` | Denklik kontrolü şablonu, 60 metin |

### Dağılımlar

Kişi sayısı × etiket (`joint_quotas_full` ile birebir aynı):

| Kişi sayısı | önce | sonra | belirlenemez | Toplam |
|---|---|---|---|---|
| 3 | 6 | 5 | 5 | 16 |
| 4 | 6 | 6 | 5 | 17 |
| 5 | 5 | 6 | 6 | 17 |
| **Toplam** | **17** | **17** | **16** | **50** |

İpucu sayısı: 2 ipucu 18 vaka, 3 ipucu 15 vaka, 4 ipucu 17 vaka.

| Kişi × ipucu | 2 | 3 | 4 |
|---|---|---|---|
| 3 kişi | 16 | – | – |
| 4 kişi | 2 | 13 | 2 |
| 5 kişi | – | 2 | 15 |

Her dil × koşul grubunda 50 metin vardır; etiket dağılımı her grupta vakalarınkiyle aynıdır (17/17/16).
Tam set ile pilot vakaları arasında ortak vaka yok (ayrı seed: 42 ve 7).

### Kontroller

| Kontrol | Sonuç |
|---|---|
| 50 vaka, kimlikler `V001` … `V050` | ✅ |
| Çapraz tablo `joint_quotas_full` ile birebir | ✅ |
| `check_cases` hatasız (her vaka yeniden çözüldü, cevap doğru) | ✅ |
| Gereksiz ipucu yok (`redundant_clues` her vakada boş) | ✅ |
| 300 metin, kimlikler `V001-tr-A` … `V050-en-C` sırayla ve benzersiz | ✅ |
| Gold etiketleri çözücünün cevabından (EN'de `labels` sırasıyla çevrildi) | ✅ |
| Aynı vaka ve dilde soru satırı, cevap satırı ve sistem mesajı üç koşulda aynı | ✅ |
| Türkçe karakterler düzgün (kaçış dizisi yok, bozuk kodlama yok, NFC, satır sonu `\n`) | ✅ |
| Aynı seed ile ikinci üretim: vaka ve metin dosyaları bayt bayt aynı | ✅ |
| Dosya adı Colab'ın beklediği adla aynı (`generation.prompt_file` = `{run}_prompts.jsonl`, `PROMPTS = "full"` → `full_prompts.jsonl`) | ✅ |

`denklik.csv`: her dil × koşul grubundan (6 grup) `seed: 42` ile 10 metin seçildi; her grupta 5 metni
Miray, 5 metni Aleyna okuyacak. Sütunlar: `prompt_id`, `okuyan`, `metin` (kullanıcı mesajı),
`karsilik` (aynı vaka ve koşulun öteki dildeki metni: tr için en, en için tr), `dogal_mi`,
`tr_en_denk_mi`, `not` (son üçü boş). Dosya Excel'de Türkçe karakterler düzgün görünsün
diye UTF-8 (BOM'lu) yazıldı.

## Denklik kontrolü

**Dosya:** `reports/denklik.csv` (sayılar dosyadan kodla sayıldı)

- **Seçim:** 300 metinden 60 metin; her dil × koşul grubundan (tr-A, tr-B, tr-C, en-A, en-B, en-C)
  `seed: 42` ile 10'ar metin (`notebooks/02_render.ipynb`). 60 metin 37 farklı vakadan geliyor.
- **Okuyanlar:** Miray 30, Aleyna 30 metin; her grupta 5 metni Miray, 5 metni Aleyna okudu. Her
  metin, öteki dildeki karşılığıyla (`karsilik`) yan yana okundu.
- **Sorular:**
  - `dogal_mi`: Metin kendi dilinde doğal mı ve ekler doğru mu (ör. ayrılma hâli ekinin ünlü ve
    ünsüz uyumu)?
  - `tr_en_denk_mi`: Her ipucu ve soru öteki dildeki karşılığıyla aynı isimleri, aynı sırayı ve aynı
    yönü veriyor mu?
- **Sonuç:** 60 metin × 2 soru = 120 karar; 120'si de "evet" (`dogal_mi` 60/60, `tr_en_denk_mi`
  60/60). Düzeltilmesi gereken metin çıkmadı; metinler değiştirilmedi.
- **Not düşülen iki nokta** (ikisi de Miray'ın notu, ikisinde de iki cevap "evet"):
  1. `V041-tr-A`: Türkçe talimatta hitap karışık ("Soruyu tekrar etme" sen, "yazın" siz). Bütün
     TR metinlerde aynı; anlamı etkilemiyor.
  2. `V018-en-A`: TR talimatta "Türkçe olarak" dil şartı var, EN talimatta yok. Pilotta dil
     karışması yüzünden bilinçli eklendi (`pilot.md`); ipucu ve soru denkliğini etkilemiyor.

## Colab çalıştırması

**Tarih:** 9 Aralık 2026 (cevaplardaki `run_at`: 10:29–10:39 UTC) · **Çalıştıran:** Aleyna ·
**Notebook:** `notebooks/04_run_models_colab.ipynb` (çıktılarıyla; Pilot 3 çıktıları git geçmişinde)

Ayarlar: `BRANCH = "asama-08-tam-deney"`, `RUN = "full"`, `PROMPTS = "full"`,
`MODELS = ["kumru", "qwen7b"]`. Notebookta yalnızca ayar hücresi değişti; öteki hücrelerin kodu aynı.

| | Kumru-2B | Qwen2.5-7B-Instruct |
|---|---|---|
| Yükleme | float16 | 4-bit NF4, hesaplama float16 |
| Revision | `0b3cf37f…` (config ile aynı) | `a09a3545…` (config ile aynı) |
| Cevap | 300 | 300 |
| Boş cevap | 0 | 0 |
| Toplam süre (indirme ve yükleme dahil) | 163 sn (metin başına 0,54 sn) | 522 sn (metin başına 1,74 sn) |
| Yalnızca üretim (cevaplardaki `seconds` toplamı) | 71,6 sn (metin başına 0,24 sn) | 89,3 sn (metin başına 0,30 sn) |
| Belirlenimcilik (ilk 5 metin ikinci kez) | değişen yok | değişen yok |

- **GPU:** Tesla T4. Adım 3 indirme dahil yaklaşık 11 dk, belirlenimcilik yaklaşık 1 dk sürdü.
- **Sürümler:** Python 3.13.16, torch 2.14.1+cu130, transformers 5.24.1, accelerate 1.16.0,
  huggingface_hub 1.33.0, bitsandbytes 0.50.2 (`requirements-colab.txt` ile birebir).
- **Kontrol hücresi:** geçti (prompt_id sırası, revision, cevapta prompt yok, boş cevap yok).
- **Bilgisayarda yeniden kontrol:** iki dosyada da 300 satır; `prompt_id` sırası ve prompt alanları
  (`system`, `user`, `gold` …) `full_prompts.jsonl` ile birebir; `model_name` ve `revision` config ile
  aynı.
- **Çıktılar:** `data/responses/full_kumru.jsonl`, `data/responses/full_qwen7b.jsonl` (ham, düzenlenmedi).

## Sorunlar

Colab çalıştırmasında sorun çıkmadı (hata yok, bağlantı kesilmedi, yeniden başlatma gerekmedi).
