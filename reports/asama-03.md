# Aşama 3 – Cevap programı (çözücü) ve vaka üretici

**Dal:** `asama-03-cozucu` · **Yapan:** Miray

## Ne yapıldı

- `config.yaml`'a `names` (isim → ayrılma hali), `labels` (tr/en) ve `cases` (vaka sayıları,
  kişi/ipucu sınırları, kişi sayısı × etiket ortak kota tabloları `joint_quotas_pilot` /
  `joint_quotas_full`, kimlik biçimi, deneme sınırı, pilot dosya adı) eklendi.
- `src/config.py`: `load_config` ayarları okur, `paths` yollarını proje köküne göre tam yola çevirir.
- `src/io_utils.py`: `read_jsonl` / `write_jsonl` (UTF-8, `ensure_ascii=False`, satır sonu `\n`).
- `src/solver.py`: `consistent_orders` bütün sıralamaları dener (`itertools.permutations`) ve
  ipuçlarına uyanları döndürür. `solve` bu sıralamalara bakarak önce / sonra / belirlenemez
  cevabını verir; ipuçları çelişkiliyse `None` döndürür. `redundant_clues` diğer ipuçlarından
  zaten çıkan (gereksiz) ipuçlarını bulur.
- `src/generate.py`: `make_candidate` (gizli sıraya uyan ipuçlarından tek aday üretir; gereksiz
  ipucu içeren adayı reddeder), `generate_cases` (bir adayı ancak (kişi sayısı, etiket)
  hücresinde yer varsa kabul eder, kimlik verir), `quota_cells` / `cell_counts` (kota tablosunu
  ve üretilen vakaları aynı hücre sayacına çevirir), `check_cases` (gereksiz ipucu dahil bütün
  kuralları assert ile sınar), `main` (`python -m src.generate` komutu pilot setini yazar).
- `tests/test_solver.py` (6 test) ve `tests/test_generate.py` (9 test).
- `notebooks/01_cases.ipynb`: konu anlatımı, örnekler, ortak kota tablosu, pilot tablosu,
  kişi sayısı × etiket çapraz tabloları (pilot ve tam set denemesi), kontrol ve kaydetme.
- `data/cases/pilot_cases.jsonl`: 10 pilot vaka.

## Neden

Dil modellerini puanlayabilmek için her vakanın doğru cevabının kesin olarak bilinmesi gerekir.
Doğru cevabı insan ya da model değil, her zaman `solve` bulur. Bir vakada en çok 5 kişi olduğu
için en çok 5! = 120 sıralama denenir; kaba kuvvet hem hızlı hem de doğrulaması kolay bir
yöntemdir. Etiket dengesi modelin hep aynı cevabı vererek yüksek puan almasını engeller.
Kişi sayısı dengesi setin kolay 3 kişilik vakalarla dolmasını önler; ilk denemede bu vakalar
tam setin 26/50'siydi. Kişi sayısı ve etiket için ayrı kotalar yetmedi: ikisi birbirine bağlı
kalıyordu (3 kişilik 16 vakanın 11'i "belirlenemez", 4 kişilik 17 vakanın 12'si "önce").
Böyle olunca kişi sayısının etkisi etiketin etkisinden ayrılamazdı. Ortak kota tablosu her
(kişi sayısı, etiket) hücresini ayrı doldurduğu için iki etken birbirinden bağımsız kalır.
Gereksiz ipucu yasağı sayesinde her ipucu cevaba gerçekten katkı verir
ve ipucu sayısı vakanın zorluğunu daha doğru yansıtır. Seed kullanıldığı için iki ekip üyesi
aynı vakaları üretir.

## Sonuçlar

| Kontrol | Sonuç |
|---|---|
| pytest | 15/15 geçti |
| black (`--line-length 100`) / flake8 (`--max-line-length 100`) | temiz (`src`, `tests`, notebook kodu) |
| Notebook | `nbconvert --execute` ile baştan sona hatasız çalıştı |
| Pilot | 10 satır, P01..P10; her hücre ortak kotayla aynı (aşağıda) |
| Gereksiz ipucu | Hiçbir vakada yok (`check_cases` ile sınandı) |
| Tekrarlanabilirlik | İki ayrı üretimde ve notebook kaydında SHA-256 aynı (`6D2B6C2D…D368195D`) |
| Kodlama | Dosyada `\u` kaçış dizisi yok; "önce" olduğu gibi yazılıyor |
| Tam set denemesi (seed 42) | 50 vaka, V001..V050; her hücre ortak kotayla aynı; kaydedilmedi |

Kişi sayısı × etiket çapraz tabloları:

| Pilot | önce | sonra | belirlenemez | Toplam |
|---|---|---|---|---|
| 3 kişi | 1 | 1 | 1 | 3 |
| 4 kişi | 2 | 1 | 1 | 4 |
| 5 kişi | 1 | 1 | 1 | 3 |
| Toplam | 4 | 3 | 3 | 10 |

| Tam set denemesi | önce | sonra | belirlenemez | Toplam |
|---|---|---|---|---|
| 3 kişi | 6 | 5 | 5 | 16 |
| 4 kişi | 6 | 6 | 5 | 17 |
| 5 kişi | 5 | 6 | 6 | 17 |
| Toplam | 17 | 17 | 16 | 50 |

## Değişen dosyalar

- `config.yaml` (yalnızca ekleme)
- `src/config.py`, `src/io_utils.py`, `src/solver.py`, `src/generate.py` (yeni)
- `tests/test_solver.py`, `tests/test_generate.py` (yeni)
- `notebooks/01_cases.ipynb` (yeni)
- `data/cases/pilot_cases.jsonl` (yeni)
- `reports/asama-03.md` (bu dosya)

## Sorunlar ve çözümleri

- **`git pull` SSL hatası** (`unable to get local issuer certificate`): Dal, yerel `main`
  (`1c799ab`) üzerinden açıldı. Olası çözüm: `git config --global http.sslBackend schannel`.
- **`src` paketinin bulunması:** `src/__init__.py`, `conftest.py` ya da pytest ayar dosyası
  izinli dosya listesinde değil. Bu yüzden testler `python -m pytest` ile çalıştırılıyor; `-m`
  proje kökünü Python yoluna ekler. Notebook proje kökünü `sys.path`'e kendisi ekliyor.
- **Kimlik haneleri ve sabitler:** P01 (2 hane) ve V001 (3 hane) için `cases.id_width`; önekler,
  deneme sınırı (`max_attempts`) ve pilot dosya adı da koda yazılmasın diye `config.yaml`'a eklendi.
- **3 kişilik vakalar:** 3 kişide yalnızca 3 çift var; soru için bir çift boşta kalmalı. Bu yüzden
  ipucu üst sınırı `min(clues_max, çift sayısı - 1)` alındı.
- **black ve notebook:** `black` notebook'u doğrudan biçimlendirmek için `black[jupyter]` ister
  (yeni paket, eklenmedi). Notebook'un kod hücreleri ayrı bir dosyaya çıkarılıp black ve
  flake8 ile denetlendi; ikisi de temiz.
- **Çalıştırma artıkları:** Çalıştırmalar `__pycache__/` ve `.pytest_cache/` klasörleri
  bırakabiliyor. `__pycache__/` zaten `.gitignore`'da; `.pytest_cache/` değil, bu yüzden silindi.
- **Gereksiz ipuçları (karar):** İlk pilotta bazı ipuçları diğerlerinden zaten çıkıyordu. Kural
  şu: bir ipucu çıkarılınca `solve` diğer ipuçlarıyla yine "önce" diyorsa o ipucu gereksizdir
  ve aday reddedilir. Eski P01 (Ece<Burcu, Burcu<Deniz varken Ece<Deniz) artık `check_cases`'ten
  geçmiyor; bunu bir test sınıyor.
- **Etiket ile kişi sayısının bağlı kalması (karar):** Önce ayrı etiket ve kişi sayısı
  kotaları denendi; toplamlar tuttu ama hücreler dengesiz kaldı (bkz. Neden). Ayrı kotalar
  (`quotas_*`, `people_quotas_*`) `config.yaml`'dan kaldırıldı ve yerine tek kaynak olarak
  `joint_quotas_*` tabloları kondu. Satır ve sütun toplamları eskisiyle aynı. Pilot seti bu
  kurallarla baştan üretildi.

## Açık sorular

1. `.pytest_cache/` satırı `.gitignore`'a eklensin mi? (Bu aşamada izinli dosya değildi.)
