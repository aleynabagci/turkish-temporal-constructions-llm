"""Puanlanmış cevaplardan sonuç tablolarını ve doğruluk grafiğini üreten fonksiyonlar (Aşama 9).

Doğruluk = doğru / toplam; geçersiz cevaplar toplamda kalır ve yanlış sayılır.
Tablolar kayıtların sırasını izler: model, dil ve koşul ilk göründükleri sırayla dizilir.
"""

from collections import Counter
from itertools import combinations
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

# Gruplama anahtarları: ana tablo ve eşlenik tablo bu sırayla dizilir.
GROUP_KEYS = ["model", "lang", "condition"]


def results_table(scored: list[dict]) -> pd.DataFrame:
    """Model × dil × koşul için n_total, n_correct, accuracy ve n_invalid tablosunu döndürür."""
    df = pd.DataFrame(scored)
    table = (
        df.groupby(GROUP_KEYS, sort=False)
        .agg(
            n_total=("correct", "size"),
            n_correct=("correct", "sum"),
            n_invalid=("valid", lambda v: int((~v.astype(bool)).sum())),
        )
        .reset_index()
    )
    table["n_correct"] = table["n_correct"].astype(int)
    # Payda her zaman toplam: geçersizleri çıkarmak sonucu olduğundan iyi gösterir.
    table["accuracy"] = table["n_correct"] / table["n_total"]
    return table[[*GROUP_KEYS, "n_total", "n_correct", "accuracy", "n_invalid"]]


def label_distribution(cases: list[dict], labels: list[str] | None = None) -> pd.DataFrame:
    """Doğru etiket başına vaka sayısını ve oranını döndürür; labels verilirse o sırayla dizer."""
    counts = Counter(case["answer"] for case in cases)
    order = labels if labels is not None else list(counts)
    rows = [{"label": label, "n_cases": counts.get(label, 0)} for label in order]
    table = pd.DataFrame(rows)
    table["share"] = table["n_cases"] / len(cases)
    return table


def majority_baseline(cases: list[dict]) -> float:
    """Hep en sık etiketi yazan bir modelin doğruluğunu (en sık etiketin oranı) döndürür."""
    counts = Counter(case["answer"] for case in cases)
    return max(counts.values()) / len(cases)


def gold_counts(scored: list[dict]) -> pd.DataFrame:
    """Her model, dil ve koşulda doğru etiketlerin (gold) sayısını döndürür."""
    df = pd.DataFrame(scored)
    return df.groupby([*GROUP_KEYS, "gold"], sort=False).size().rename("n").reset_index()


def paired_table(scored: list[dict], model: str, lang: str, cond_1: str, cond_2: str) -> dict:
    """İki koşulu vaka vaka karşılaştırır; dört sayı (ikisi doğru, yalnız biri, ikisi yanlış)."""
    correct = {
        (r["case_id"], r["condition"]): bool(r["correct"])
        for r in scored
        if r["model"] == model and r["lang"] == lang and r["condition"] in (cond_1, cond_2)
    }
    case_ids = sorted({case_id for case_id, _ in correct})
    # Eşlenik karşılaştırma: her vaka iki koşulda da bulunmalı, yoksa çift kurulamaz.
    missing = [c for c in case_ids if (c, cond_1) not in correct or (c, cond_2) not in correct]
    assert not missing, f"{model}-{lang}: iki koşulda birden olmayan vakalar {missing}"
    pairs = [(correct[(c, cond_1)], correct[(c, cond_2)]) for c in case_ids]
    return {
        "model": model,
        "lang": lang,
        "cond_1": cond_1,
        "cond_2": cond_2,
        "both_correct": sum(a and b for a, b in pairs),
        "only_first": sum(a and not b for a, b in pairs),
        "only_second": sum(b and not a for a, b in pairs),
        "both_wrong": sum(not a and not b for a, b in pairs),
    }


def paired_all(scored: list[dict]) -> pd.DataFrame:
    """Her model ve dil için bütün koşul çiftlerinin (A–B, A–C, B–C) eşlenik tablosunu döndürür."""
    df = pd.DataFrame(scored)
    conditions = list(pd.unique(df["condition"]))
    rows = []
    for model in pd.unique(df["model"]):
        for lang in pd.unique(df["lang"]):
            # combinations: A–B, A–C, B–C (her çift bir kez, koşul sırasıyla).
            for cond_1, cond_2 in combinations(conditions, 2):
                rows.append(paired_table(scored, model, lang, cond_1, cond_2))
    return pd.DataFrame(rows)


def case_attributes(cases: list[dict]) -> pd.DataFrame:
    """Vaka başına kişi sayısını, ipucu sayısını ve doğru etiketi (Türkçe) döndürür."""
    return pd.DataFrame(
        [
            {
                "case_id": c["id"],
                "n_people": len(c["people"]),
                "n_clues": len(c["clues"]),
                "answer": c["answer"],
            }
            for c in cases
        ]
    )


def breakdown_table(
    scored: list[dict], cases: list[dict], by: str, order: list | None = None
) -> pd.DataFrame:
    """Model × dil × koşul içinde vaka özelliğine (n_people, n_clues, answer) göre doğruluk."""
    df = pd.DataFrame(scored).merge(case_attributes(cases), on="case_id", how="left")
    assert df["n_people"].notna().all(), "Puanlanmış kayıtlarda vaka dosyasında olmayan case_id"
    table = (
        df.groupby([*GROUP_KEYS, by], sort=False)
        .agg(n_total=("correct", "size"), n_correct=("correct", "sum"))
        .reset_index()
    )
    table["n_correct"] = table["n_correct"].astype(int)
    table["accuracy"] = table["n_correct"] / table["n_total"]
    # Model × dil × koşul ilk görünme sırasını korur (groupby sort=False ile gruplar bitişik);
    # grup içinde by değerleri verilen sırayla, verilmezse küçükten büyüğe dizilir.
    order = order if order is not None else sorted(table[by].unique())
    rank = {value: i for i, value in enumerate(order)}
    assert set(table[by]) <= set(rank), f"order listesinde olmayan {by} değeri"
    group = table.groupby(GROUP_KEYS, sort=False).ngroup()
    keys = pd.DataFrame({"group": group, "rank": table[by].map(rank)})
    table = table.loc[keys.sort_values(["group", "rank"]).index]
    return table.reset_index(drop=True)


def plot_accuracy(
    results: pd.DataFrame,
    baseline: float,
    path: str | Path,
    titles: dict | None = None,
    colors: dict | None = None,
) -> None:
    """Model başına bir panelde koşul × dil doğruluk çubuklarını çizer ve PNG olarak kaydeder."""
    models = list(pd.unique(results["model"]))
    langs = list(pd.unique(results["lang"]))
    conditions = list(pd.unique(results["condition"]))
    titles = titles or {}
    # Renk verilmezse matplotlib'in varsayılan sırası (C0, C1 …); iki panelde aynı dil aynı renk.
    colors = colors or {lang: f"C{i}" for i, lang in enumerate(langs)}
    width = 0.8 / len(langs)

    fig = Figure(figsize=(5 * len(models), 4.2), layout="constrained")
    axes = fig.subplots(1, len(models), sharey=True, squeeze=False)[0]
    for ax, model in zip(axes, models):
        for j, lang in enumerate(langs):
            rows = results[(results["model"] == model) & (results["lang"] == lang)]
            rows = rows.set_index("condition").loc[conditions]
            xs = [i + (j - (len(langs) - 1) / 2) * width for i in range(len(conditions))]
            bars = ax.bar(xs, rows["accuracy"], width, label=lang.upper(), color=colors[lang])
            labels = [f"{c}/{t}" for c, t in zip(rows["n_correct"], rows["n_total"])]
            ax.bar_label(bars, labels=labels, padding=2, fontsize=9)
        # Taban çizgisinin adı lejantta; çubuk etiketlerinin üstüne yazı binmesin.
        ax.axhline(
            baseline,
            linestyle="--",
            color="gray",
            linewidth=1,
            label=f"En sık etiket (%{baseline * 100:.0f})",
        )
        ax.set_xticks(range(len(conditions)), conditions)
        ax.set_title(titles.get(model, model))
        ax.set_xlabel("Koşul")
        ax.set_ylim(0, 1.08)
    axes[0].set_ylabel("Doğruluk (doğru / toplam)")
    axes[-1].legend(loc="upper right")

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)


def write_csv(table: pd.DataFrame, path: str | Path) -> None:
    """Tabloyu UTF-8 (BOM'lu, Excel için) ve LF satır sonuyla CSV olarak yazar."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False, encoding="utf-8-sig", lineterminator="\n")
