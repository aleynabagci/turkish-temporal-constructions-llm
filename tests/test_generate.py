"""Vaka üreticinin kota, kimlik ve tekrarlanabilirlik testleri."""

from collections import Counter

import pytest

from src.config import load_config
from src.generate import cell_counts, check_cases, generate_cases, quota_cells
from src.io_utils import read_jsonl, write_jsonl

CFG = load_config()
CASES_CFG = CFG["cases"]


def make_pilot(seed: int) -> list[dict]:
    """Pilot ayarlarıyla verilen seed için vakaları üretir."""
    return generate_cases(
        CFG, CASES_CFG["n_pilot"], CASES_CFG["joint_quotas_pilot"], seed, CASES_CFG["prefix_pilot"]
    )


def make_full(seed: int) -> list[dict]:
    """Tam set ayarlarıyla verilen seed için vakaları üretir."""
    return generate_cases(
        CFG, CASES_CFG["n_full"], CASES_CFG["joint_quotas_full"], seed, CASES_CFG["prefix_full"]
    )


SETS = [(make_pilot, CFG["pilot_seed"], "pilot"), (make_full, CFG["seed"], "full")]

# Satır ve sütun toplamları: ortak tablo eski ayrı kotalarla aynı toplamları vermeli.
EXPECTED_TOTALS = {
    "pilot": ({"önce": 4, "sonra": 3, "belirlenemez": 3}, {3: 3, 4: 4, 5: 3}),
    "full": ({"önce": 17, "sonra": 17, "belirlenemez": 16}, {3: 16, 4: 17, 5: 17}),
}


@pytest.mark.parametrize(("maker", "seed", "name"), SETS)
def test_every_cell_is_exact(maker, seed: int, name: str) -> None:
    """Her (kişi sayısı, etiket) hücresi config.yaml'daki ortak kotayla birebir aynı olmalı."""
    cases = maker(seed)
    assert cell_counts(cases) == quota_cells(CASES_CFG[f"joint_quotas_{name}"])
    check_cases(cases, CFG)


@pytest.mark.parametrize(("maker", "seed", "name"), SETS)
def test_row_and_column_totals(maker, seed: int, name: str) -> None:
    """Etiket (sütun) ve kişi sayısı (satır) toplamları beklenen değerlerle aynı olmalı."""
    cases = maker(seed)
    labels, people = EXPECTED_TOTALS[name]
    assert Counter(case["answer"] for case in cases) == Counter(labels)
    assert Counter(len(case["people"]) for case in cases) == Counter(people)
    assert len(cases) == CASES_CFG[f"n_{name}"]


def test_wrong_quota_total_is_rejected() -> None:
    """Ortak kota toplamı vaka sayısını tutmazsa üretici hata vermeli."""
    with pytest.raises(ValueError):
        generate_cases(CFG, 11, CASES_CFG["joint_quotas_pilot"], 7, CASES_CFG["prefix_pilot"])


def test_redundant_clue_fails_check() -> None:
    """Eski P01: Ece<Burcu ve Burcu<Deniz varken Ece<Deniz gereksiz; check_cases reddetmeli."""
    case = {
        "id": "T01",
        "people": ["Burcu", "Deniz", "Kaan", "Ece"],
        "clues": [["Kaan", "Deniz"], ["Burcu", "Deniz"], ["Ece", "Burcu"], ["Ece", "Deniz"]],
        "question": ["Kaan", "Ece"],
        "answer": "belirlenemez",
    }
    with pytest.raises(AssertionError, match="gereksiz ipucu"):
        check_cases([case], CFG)
    # Gereksiz ipucu çıkarılınca aynı vaka kontrolden geçmeli.
    case["clues"] = case["clues"][:3]
    check_cases([case], CFG)


def test_ids_are_unique_and_ordered() -> None:
    """Pilot kimlikleri P01..P10, tam set kimlikleri V001..V050 olmalı."""
    pilot_ids = [case["id"] for case in make_pilot(CFG["pilot_seed"])]
    full_ids = [case["id"] for case in make_full(CFG["seed"])]
    assert pilot_ids == [f"P{i:02d}" for i in range(1, 11)]
    assert full_ids == [f"V{i:03d}" for i in range(1, 51)]
    assert len(set(full_ids)) == len(full_ids)


def test_same_seed_same_result(tmp_path) -> None:
    """Aynı seed iki kez çalışınca vakalar ve yazılan dosya bayt bayt aynı olmalı."""
    first, second = make_pilot(CFG["pilot_seed"]), make_pilot(CFG["pilot_seed"])
    assert first == second
    write_jsonl(tmp_path / "a.jsonl", first)
    write_jsonl(tmp_path / "b.jsonl", second)
    assert (tmp_path / "a.jsonl").read_bytes() == (tmp_path / "b.jsonl").read_bytes()
    assert read_jsonl(tmp_path / "a.jsonl") == first


def test_different_seed_different_result() -> None:
    """Farklı seed farklı vakalar vermeli (seed gerçekten kullanılıyor mu?)."""
    assert make_pilot(CFG["pilot_seed"]) != make_pilot(CFG["pilot_seed"] + 1)
