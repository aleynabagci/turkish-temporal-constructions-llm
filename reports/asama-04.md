# Aşama 4 – Metin şablonları

**Dal:** `asama-04-sablonlar` · **Yapan:** Miray

## Ne yapıldı

- `config.yaml`'a `prompts` bölümü eklendi: `langs` (tr, en), `conditions` (A, B, C),
  `clue_templates` (dil × koşul ipucu kalıpları), `question` ve `system` (dil başına),
  `clue_sep` (ipuçları arası tek boşluk), `user_sep` (ipuçları ile soru arası `\n`) ve
  `pilot_file`. Şablonlar görev tanımından harfi harfine yazıldı.
- `src/render.py`:
  - `ablative`: ismin ayrılma hali biçimini `names` sözlüğünden okur; isim yoksa açık bir
    `KeyError` verir.
  - `render_clue`: tek bir `[X, Y]` ipucunu, verilen dil ve koşulun kalıbıyla cümleye çevirir.
  - `render_question`: soru satırını yazar.
  - `render_user`: ipuçlarını tek paragraf yapar ve altına soru satırını ekler.
  - `gold_label`: Türkçe cevabı `labels` listelerinin sırasına göre istenen dile çevirir.
  - `render_case`: bir vakanın 6 metin kaydını üretir.
  - `render_all`: kayıtları vaka, dil, koşul sırasıyla tek listede döndürür.
- `tests/test_render.py` (7 test):
  - Zincir vakasının 6 kaydı elle yazılmış beklenen metinlerle birebir aynı; TR-C metni ayrıca
    tek başına da sınandı.
  - `render_clue` örnekleri: `Kaan'dan`; C koşulunda Y'nin cümle başına geçmesi.
  - Sözlükte olmayan isim hata veriyor (tr ve en).
  - EN gold eşlemesi doğru.
  - `render_all` sırası doğru.
- `notebooks/02_render.ipynb` şu bölümlerden oluşuyor:
  - üç yapının konu anlatımı,
  - tek ipucunun altı kalıbı,
  - 60 metnin üretimi,
  - P02'nin 6 metni,
  - kontrol ve kaydetme hücreleri.
- `data/prompts/pilot_prompts.jsonl`: 10 vaka × 6 = 60 metin.

## Neden

- **Tek değişken:** Modelin doğruluğundaki farkın yalnızca dil bilgisi yapısından gelmesi
  için kişiler, ipucu sırası, soru, talimat ve sistem mesajı üç koşulda aynı tutuldu. Kontrol
  hücresi bunu her vaka ve dil için sınar.
- **Şablonlar config'de:** Metinler koda gömülürse bir kelimeyi değiştirmek kod değiştirmek
  olur ve gözden kaçabilir. config'de dururlarsa deney dondurulurken tek yerden görülürler.
- **Ayrılma hali sözlükten:** `-den/-dan/-ten/-tan` ünlü uyumu ve sert ünsüze bağlıdır. Kural
  yazmak yerine 10 ismin biçimi elle yazıldı. Bilinmeyen bir isim için sessizce yanlış ek
  üretmek yerine hata verilir. Hata EN metinlerde de verilir, böylece iki dilin isim kümesi
  ayrışamaz.
- **Gold eşlemesi sıradan:** `labels.tr` ve `labels.en` aynı sırada olduğu için ayrı bir
  çeviri sözlüğü tutulmadı; tek kaynak config'deki listelerdir.
- **Beklenen metinler testte elle yazıldı:** Testler config'den metin üretseydi, şablondaki
  bir yazım hatası testte de aynen tekrar eder ve test yine geçerdi. Elle yazılan metinler
  bu hatayı yakalar.

## Sonuçlar

- 60 metin, kimlikler `P01-tr-A` … `P10-en-C`, hepsi benzersiz.
- TR gold = vakanın cevabı; EN gold = İngilizce karşılığı (önce→before, sonra→after,
  belirlenemez→cannot be determined).
- Aynı vaka ve dilde soru satırı ve sistem mesajı üç koşulda birebir aynı, ipucu paragrafları
  ise üç koşulda birbirinden farklı.
- C metinlerinde `gelmeden` sayısı, A metinlerinde `önce geldi` (EN: `arrived before`) sayısı
  ipucu sayısına eşit.
- Dosyada `\u00..` kaçış dizisi yok; Türkçe karakterler olduğu gibi yazılmış.
- `pytest`: 22 test geçti (Aşama 3'ten 15, yeni 7). `black -l 100` ve
  `flake8 --max-line-length 100` (`src`, `tests`) temiz.
- Üretilen metinler `proje-plani.md` Bölüm 5 ve 9'daki şablon ve örnek metinlerle aynı.

Örnek, P02 (cevap: belirlenemez), TR-C:

> Burcu gelmeden önce Ali geldi. Burcu gelmeden önce Zeynep geldi.
> Soru: Ali, Zeynep'ten önce mi geldi, sonra mı? Yalnızca şu kelimelerden birini yazın: önce, sonra, belirlenemez.

## Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| `config.yaml` | Yalnızca yeni `prompts` bölümü eklendi |
| `src/render.py` | Yeni |
| `tests/test_render.py` | Yeni |
| `notebooks/02_render.ipynb` | Yeni, baştan sona çalıştırıldı |
| `data/prompts/pilot_prompts.jsonl` | Yeni, 60 satır |
| `reports/asama-04.md` | Yeni (bu dosya) |

Aşama 3 dosyalarına dokunulmadı.

## Sorunlar ve çözümleri

1. **black notebook'u doğrudan denetleyemedi:** `.ipynb` için `black[jupyter]` eki gerekiyor
   ve yeni kütüphane eklenmeyecekti. Çözüm: notebook'un yalnızca kod hücreleri `nbconvert` ile
   geçici bir `.py` dosyasına aktarıldı ve black ile flake8 bu dosyada çalıştırıldı. flake8
   temiz çıktı. `sys.path` ayarından sonra gelen importlar için E402 uyarısı yok sayıldı;
   01 notebook'u da aynı biçimde. black, dışa aktarmanın dosya sonuna eklediği boş satır
   dışında bir değişiklik önermedi.
2. **Kontrol sayımlarında soru satırı karışabilir miydi?** Soru satırında "önce mi geldi" geçer,
   "önce geldi" geçmez; "gelmeden" hiç geçmez. Bu yüzden sayımlar bütün kullanıcı mesajında
   yapıldığında da yalnızca ipuçları sayılmış oluyor.
3. **black tırnak düzeltmesi:** `ablative` içindeki hata mesajında black tırnak biçimini
   değiştirdi; anlam aynı kaldı.

## Açık sorular

1. Plan (Bölüm 11, açık soru 5) "üretilen metinler farklı çıkarsa plan güncellenecek" diyordu.
   Metinler aynı çıktı; bu açık soru kapatılabilir. Plan dosyası bu aşamada izinli dosya
   olmadığı için değiştirilmedi.
2. Tam set (50 vaka, `V001..V050`) henüz kaydedilmedi; tam setin metinleri (300 metin)
   Aşama 8'de deney dondurulduktan (`deney-dondur` etiketi) sonra, aynı dondurulmuş
   fonksiyonlarla `seed: 42` ile üretilecek.
3. Repoda black/flake8 ayar dosyası yok, satır sınırı komut satırında veriliyor
   (`-l 100`, `--max-line-length 100`). Bir `pyproject.toml`/`setup.cfg` eklensin mi?
