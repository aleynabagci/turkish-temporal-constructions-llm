"""Puanlanmış cevapları hata kategorilerine ayıran ve hata tablolarını üreten fonksiyonlar.

Aşama 10 (hata analizi).

Kategoriler (her cevaba bir tane):
- dogru: geçerli ve doğru,
- ters_cevirme: doğru etiket önce/sonra, model tersini yazmış,
- tahmin_yurutme: doğru etiket belirlenemez, model önce/sonra yazmış,
- asiri_temkin: doğru etiket önce/sonra, model belirlenemez yazmış,
- gecersiz: valid = false (puanlama kuralı etiketi bulamamış).

Etiketler config.yaml'daki labels listelerinden okunur; listelerin sırası iki dilde aynıdır
(önce = before, sonra = after, belirlenemez = cannot be determined), bu yüzden İngilizce
etiketler Türkçeleriyle aynı biçimde eşlenir.
"""

import random
import re
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from src.config import load_config
from src.scoring import label_pattern, normalize, strip_answer_cue

# Kategoriler bu sırayla dizilir (tablolar, grafik, rapor).
CATEGORIES = ["dogru", "ters_cevirme", "tahmin_yurutme", "asiri_temkin", "gecersiz"]
ERROR_CATEGORIES = CATEGORIES[1:]
# Geçersiz alt türleri; kurallar invalid_subtype'ta, bu sırayla denenir.
INVALID_SUBTYPES = ["bos", "iki_etiket", "yanlis_dil", "kisa_etiketsiz", "aciklama_uzun"]
# Kısa/uzun sınırı: etiket içermeyen bir cevap en çok bu kadar kelimeyse kisa_etiketsiz sayılır.
# Kelimeler normalleştirilmiş cevapta (noktalama ve "Cevap:"/"Answer:" atıldıktan sonra) sayılır.
SHORT_MAX_WORDS = 3
GROUP_KEYS = ["model", "lang", "condition"]
# Yazılan etiket tablosunun sütunları; config.yaml'daki labels listelerinin sırasıyla eşlenir.
ANSWER_LABEL_COLUMNS = ["once", "sonra", "belirlenemez"]


def categorize(gold: str, parsed: str, valid: bool, lang: str, cfg: dict | None = None) -> str:
    """Bir cevabın hata kategorisini döndürür (dogru, ters_cevirme, … , gecersiz)."""
    if not valid:
        return "gecersiz"
    cfg = cfg or load_config()
    labels = cfg["labels"][lang]
    assert gold in labels and parsed in labels, f"{lang}: bilinmeyen etiket {gold!r}/{parsed!r}"
    if parsed == gold:
        return "dogru"
    # labels sırası: [önce, sonra, belirlenemez] / [before, after, cannot be determined].
    undetermined = labels[2]
    if gold == undetermined:
        return "tahmin_yurutme"  # doğru cevap belirlenemez; model önce/sonra demiş
    if parsed == undetermined:
        return "asiri_temkin"  # doğru cevap kesin; model belirlenemez demiş
    return "ters_cevirme"  # doğru cevap önce iken sonra (ya da tersi)


def invalid_subtype(raw_response: str, lang: str, cfg: dict | None = None) -> str:
    """Geçersiz bir cevabın alt türünü ham cevaba bakarak döndürür.

    Kurallar sırayla denenir; ilk tutan kural alt türü verir:
    1. bos: normalleştirilmiş cevap ("Cevap:"/"Answer:" atıldıktan sonra) boş.
    2. iki_etiket: cevapta kendi dilinin etiketlerinden en az iki farklısı tam kelime olarak geçiyor
       (ör. soruyu tekrar eden "Did X arrive before or after Y?").
    3. yanlis_dil: kendi dilinin etiketi yok, öteki dilin etiketi tam kelime olarak geçiyor
       (ör. Türkçe metne "after").
    4. kisa_etiketsiz: hiçbir etiket yok ve cevap en çok SHORT_MAX_WORDS (3) kelime
       (ör. "E", "Burcu").
    5. aciklama_uzun: geri kalan her şey; etiketin yanında başka kelimeler ya da etiketsiz,
       3 kelimeden uzun cevap (ipucu tekrarı, soru tekrarı, cümle).
    """
    cfg = cfg or load_config()
    body = strip_answer_cue(normalize(raw_response or "", lang), lang, cfg)
    if not body:
        return "bos"

    def found(label_lang: str) -> list[str]:
        # Öteki dilin etiketi de cevabın kendi dilinde normalleştirilmiş metinde aranır.
        return [
            label
            for label in cfg["labels"][label_lang]
            if re.search(label_pattern(label, lang), body)
        ]

    if len(found(lang)) >= 2:
        return "iki_etiket"
    other = next(other for other in cfg["labels"] if other != lang)
    if not found(lang) and found(other):
        return "yanlis_dil"
    # Buraya gelen cevapta öteki dilin etiketi yok; kendi dilinde de etiket yoksa uzunluğa bakılır.
    if not found(lang) and len(body.split()) <= SHORT_MAX_WORDS:
        return "kisa_etiketsiz"
    return "aciklama_uzun"


def add_categories(scored: list[dict], cfg: dict | None = None) -> pd.DataFrame:
    """Kayıtları tabloya çevirir ve kategori ile geçersiz alt türü sütunlarını ekler."""
    cfg = cfg or load_config()
    df = pd.DataFrame(scored)
    df["kategori"] = [
        categorize(r["gold"], r["parsed"], bool(r["valid"]), r["lang"], cfg) for r in scored
    ]
    df["gecersiz_alt_turu"] = [
        "" if r["valid"] else invalid_subtype(r.get("raw_response", ""), r["lang"], cfg)
        for r in scored
    ]
    return df


def error_table(scored: list[dict], cfg: dict | None = None) -> pd.DataFrame:
    """Model × dil × koşul için her kategorinin sayısını döndürür (kategoriler sütunlarda)."""
    df = add_categories(scored, cfg)
    table = (
        df.groupby([*GROUP_KEYS, "kategori"], sort=False)
        .size()
        .unstack("kategori", fill_value=0)
        .reindex(columns=CATEGORIES, fill_value=0)
    )
    table.columns.name = None
    table["n_yanlis"] = table[ERROR_CATEGORIES].sum(axis=1)
    return table.reset_index()


def answer_label_table(scored: list[dict], cfg: dict | None = None) -> pd.DataFrame:
    """Model × dil × koşul için modelin yazdığı etiketleri ve ters çevirmenin yönünü sayar.

    Etiket sütunları dilden bağımsızdır: labels listelerinin sırasıyla önce = before,
    sonra = after, belirlenemez = cannot be determined. gecersiz: etiket bulunamayan cevaplar.
    ters_sonra_once: doğru etiket sonra/after, model önce/before yazmış; ters_once_sonra: tersi.
    """
    cfg = cfg or load_config()
    df = add_categories(scored, cfg)
    # Her dilde etiketin listedeki sırası (0, 1, 2) dilden bağımsız sütun adını verir.
    column = {
        label: name
        for labels in cfg["labels"].values()
        for label, name in zip(labels, ANSWER_LABEL_COLUMNS)
    }
    df["yazilan"] = [column[p] if v else "gecersiz" for p, v in zip(df["parsed"], df["valid"])]
    df["dogru_etiket"] = df["gold"].map(column)
    table = (
        df.groupby([*GROUP_KEYS, "yazilan"], sort=False)
        .size()
        .unstack("yazilan", fill_value=0)
        .reindex(columns=[*ANSWER_LABEL_COLUMNS, "gecersiz"], fill_value=0)
    )
    table.columns.name = None
    reversed_ = df[df["kategori"] == "ters_cevirme"]
    for name, gold in [("ters_sonra_once", "sonra"), ("ters_once_sonra", "once")]:
        counts = reversed_[reversed_["dogru_etiket"] == gold].groupby(GROUP_KEYS, sort=False).size()
        table[name] = counts.reindex(table.index, fill_value=0)
    return table.reset_index()


def flip_table(scored: list[dict], cfg: dict | None = None) -> pd.DataFrame:
    """Vaka başına (model, dil) A, B, C'de doğru/yanlış durumunu ve değişim türünü döndürür.

    desen: A, B, C sırasıyla D (doğru) / Y (yanlış), ör. "DYY".
    degisim: hep_dogru (DDD), hep_yanlis (YYY) ya da degisen (koşullar arasında değişiyor).
    """
    df = add_categories(scored, cfg)
    conditions = list(pd.unique(df["condition"]))
    rows = []
    for (model, lang, case_id), group in df.groupby(["model", "lang", "case_id"], sort=False):
        by_cond = group.set_index("condition")
        missing = [c for c in conditions if c not in by_cond.index]
        assert not missing, f"{model}-{lang}-{case_id}: eksik koşul {missing}"
        correct = {c: bool(by_cond.loc[c, "correct"]) for c in conditions}
        pattern = "".join("D" if correct[c] else "Y" for c in conditions)
        if all(correct.values()):
            change = "hep_dogru"
        elif not any(correct.values()):
            change = "hep_yanlis"
        else:
            change = "degisen"
        rows.append(
            {
                "case_id": case_id,
                "model": model,
                "lang": lang,
                **{c: correct[c] for c in conditions},
                **{f"kategori_{c}": by_cond.loc[c, "kategori"] for c in conditions},
                "desen": pattern,
                "degisim": change,
            }
        )
    return pd.DataFrame(rows)


def pick_examples(
    scored: list[dict], category: str, n: int, seed: int, cfg: dict | None = None
) -> pd.DataFrame:
    """Bir kategoriden seed'li, tekrarlanabilir n rastgele örnek seçer (azsa hepsini)."""
    assert category in CATEGORIES, f"Bilinmeyen kategori: {category}"
    df = add_categories(scored, cfg)
    pool = df[df["kategori"] == category]
    rng = random.Random(seed)  # global random yok: aynı seed hep aynı örnekleri verir
    chosen = sorted(rng.sample(range(len(pool)), min(n, len(pool))))
    return pool.iloc[chosen].reset_index(drop=True)


def plot_errors(
    errors: pd.DataFrame,
    path: str | Path,
    titles: dict | None = None,
    colors: dict | None = None,
) -> None:
    """Model başına bir panel; her dil × koşul çubuğu hata kategorilerine göre yığılı çizer."""
    models = list(pd.unique(errors["model"]))
    titles = titles or {}
    colors = colors or {cat: f"C{i}" for i, cat in enumerate(ERROR_CATEGORIES)}
    names = {
        "ters_cevirme": "Ters çevirme",
        "tahmin_yurutme": "Tahmin yürütme",
        "asiri_temkin": "Aşırı temkin",
        "gecersiz": "Geçersiz",
    }

    fig = Figure(figsize=(5.5 * len(models), 4.4), layout="constrained")
    axes = fig.subplots(1, len(models), sharey=True, squeeze=False)[0]
    for ax, model in zip(axes, models):
        rows = errors[errors["model"] == model]
        ticks = [f"{lang.upper()}-{cond}" for lang, cond in zip(rows["lang"], rows["condition"])]
        xs = range(len(rows))
        bottom = [0] * len(rows)
        for cat in ERROR_CATEGORIES:
            values = rows[cat].tolist()
            # Beyaz kenar: yığılı dilimler arasında ince boşluk, komşu renkler ayrı okunur.
            bars = ax.bar(
                xs,
                values,
                0.7,
                bottom=bottom,
                label=names[cat],
                color=colors[cat],
                edgecolor="white",
                linewidth=1,
            )
            # Dilim sayısı dilimin içine; renk tek başına kimlik taşımasın. Küçük dilimlere sığmaz.
            labels = [str(v) if v >= 4 else "" for v in values]
            ax.bar_label(bars, labels=labels, label_type="center", fontsize=7, color="#191919")
            bottom = [b + v for b, v in zip(bottom, values)]
        for x, total in zip(xs, rows["n_yanlis"]):
            ax.text(x, total + 0.8, str(total), ha="center", va="bottom", fontsize=9)
        ax.set_xticks(list(xs), ticks)
        ax.set_title(titles.get(model, model))
        ax.set_xlabel("Dil – koşul")
        ax.set_ylim(0, 55)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Yanlış cevap sayısı (50 metinde)")
    axes[-1].legend(loc="upper left", fontsize=8, frameon=False)

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
