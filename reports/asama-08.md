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

## Colab çalıştırması

## Sorunlar
