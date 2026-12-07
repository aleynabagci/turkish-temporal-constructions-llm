"""Etiket kotalarına uyan, cevabı çözücüyle bulunmuş vakalar üreten üretici."""

import random
from collections import Counter
from itertools import combinations

from src.config import load_config
from src.io_utils import write_jsonl
from src.solver import redundant_clues, solve


def make_candidate(rng: random.Random, cfg: dict) -> dict | None:
    """Rastgele bir aday vaka üretir; kurallara uymayan bir aday çıkarsa None döndürür."""
    case_cfg = cfg["cases"]
    n_people = rng.randint(case_cfg["people_min"], case_cfg["people_max"])
    people = rng.sample(list(cfg["names"]), n_people)

    # Gizli gerçek sıra: yalnızca çelişkisiz ipucu üretmek için; cevabı bundan okumayız.
    hidden = rng.sample(people, n_people)
    true_pairs = [[x, y] for x, y in combinations(hidden, 2)]  # x her zaman y'den önce

    # En az bir çift soru için ipuçlarının dışında kalmalı: 3 kişide 3 çift var, en çok 2 ipucu.
    max_clues = min(case_cfg["clues_max"], len(true_pairs) - 1)
    n_clues = rng.randint(max(2, n_people - 2), max_clues)
    clues = rng.sample(true_pairs, n_clues)

    if {p for clue in clues for p in clue} != set(people):
        return None  # herkes en az bir ipucunda geçmeli
    if redundant_clues(people, clues):
        return None  # diğer ipuçlarından zaten çıkan ipucu olmamalı (örn. A<B, B<C varken A<C)

    clue_sets = [set(clue) for clue in clues]
    free_pairs = [pair for pair in combinations(people, 2) if set(pair) not in clue_sets]
    # Çifti seç, sonra yönünü karıştır: [Q1, Q2] ya da [Q2, Q1] eşit olasılıkla.
    question = rng.sample(list(rng.choice(free_pairs)), 2)

    answer = solve(people, clues, question)  # doğru cevabı her zaman çözücü bulur
    if answer is None:
        return None  # gizli sıradan geldiği için olmamalı; yine de güvenlik
    return {"people": people, "clues": clues, "question": question, "answer": answer}


def case_key(case: dict) -> tuple:
    """Aynı vakanın iki kez seçilmemesi için kişi, ipucu ve sorudan bir anahtar üretir."""
    clues = tuple(tuple(clue) for clue in case["clues"])
    return (tuple(sorted(case["people"])), clues, tuple(case["question"]))


def quota_cells(quotas: dict[int, dict[str, int]]) -> Counter:
    """Ortak kota tablosunu (kişi sayısı, etiket) -> vaka sayacına çevirir."""
    return Counter({(k, label): v for k, row in quotas.items() for label, v in row.items()})


def cell_counts(cases: list[dict]) -> Counter:
    """Vakaları (kişi sayısı, etiket) hücrelerine göre sayar."""
    return Counter((len(case["people"]), case["answer"]) for case in cases)


def generate_cases(
    cfg: dict, n: int, quotas: dict[int, dict[str, int]], seed: int, prefix: str
) -> list[dict]:
    """Her (kişi sayısı, etiket) hücresi dolana kadar aday üretir ve sıralı kimlik verir."""
    remaining = quota_cells(quotas)
    if remaining.total() != n:
        raise ValueError(f"Ortak kota toplamı {remaining.total()}, {n} olmalı")
    rng = random.Random(seed)  # global random yok: aynı seed hep aynı vakaları verir
    seen: set[tuple] = set()
    cases: list[dict] = []
    for _ in range(cfg["cases"]["max_attempts"]):
        if len(cases) == n:
            break
        candidate = make_candidate(rng, cfg)
        if candidate is None:
            continue  # kural dışı aday
        cell = (len(candidate["people"]), candidate["answer"])
        if remaining[cell] == 0:
            continue  # bu (kişi sayısı, etiket) hücresi zaten dolu
        key = case_key(candidate)
        if key in seen:
            continue
        seen.add(key)
        remaining[cell] -= 1
        cases.append(candidate)
    if len(cases) < n:
        raise RuntimeError(f"Kotalar dolmadı, kalan: {+remaining}")

    width = cfg["cases"]["id_width"][prefix]
    return [{"id": f"{prefix}{i:0{width}d}", **case} for i, case in enumerate(cases, start=1)]


def check_cases(cases: list[dict], cfg: dict | None = None) -> None:
    """Her vakayı yeniden çözer ve vaka kurallarını assert ile sınar."""
    cfg = cfg or load_config()
    ids = [case["id"] for case in cases]
    assert len(ids) == len(set(ids)), "Kimlikler benzersiz değil"
    for case in cases:
        cid, people, clues, question = case["id"], case["people"], case["clues"], case["question"]
        assert len(set(people)) == len(people), f"{cid}: aynı kişi iki kez var"
        min_clues = max(2, len(people) - 2)
        assert min_clues <= len(clues) <= cfg["cases"]["clues_max"], f"{cid}: ipucu sayısı"
        assert {p for clue in clues for p in clue} == set(people), f"{cid}: ipucunda olmayan kişi"
        assert set(question) not in [set(clue) for clue in clues], f"{cid}: soru ipuçlarında var"
        extra = redundant_clues(people, clues)
        assert not extra, f"{cid}: gereksiz ipucu {extra}"
        assert solve(people, clues, question) == case["answer"], f"{cid}: cevap yanlış"


def main() -> None:
    """Pilot setini config.yaml'daki ayarlarla üretir, sınar ve data/cases altına yazar."""
    cfg = load_config()
    case_cfg = cfg["cases"]
    cases = generate_cases(
        cfg,
        case_cfg["n_pilot"],
        case_cfg["joint_quotas_pilot"],
        cfg["pilot_seed"],
        case_cfg["prefix_pilot"],
    )
    check_cases(cases, cfg)
    write_jsonl(cfg["paths"]["cases"] / case_cfg["pilot_file"], cases)
    print(f"{len(cases)} pilot vaka yazıldı: {case_cfg['pilot_file']}")


if __name__ == "__main__":
    main()
