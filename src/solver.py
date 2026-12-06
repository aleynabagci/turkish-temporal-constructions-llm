"""Önce/sonra ipuçlarından doğru cevabı bulan kaba kuvvet çözücü (projenin kalbi)."""

from collections.abc import Sequence
from itertools import permutations

from src.config import load_config

# Etiketler config.yaml'dan gelir; sıra her zaman [önce, sonra, belirlenemez].
BEFORE, AFTER, UNDETERMINED = load_config()["labels"]["tr"]


def consistent_orders(
    people: Sequence[str], clues: Sequence[Sequence[str]]
) -> list[dict[str, int]]:
    """Bütün sıralamaları dener, ipuçlarına uyanları (kişi -> sıra no) döndürür."""
    orders = []
    for perm in permutations(people):
        # perm = ("Burcu", "Ali", "Cem") ise position = {"Burcu": 0, "Ali": 1, "Cem": 2}
        position = {person: rank for rank, person in enumerate(perm)}
        # [X, Y] ipucu "X, Y'den önce geldi" demek: X'in sıra numarası Y'ninkinden küçük olmalı.
        if all(position[x] < position[y] for x, y in clues):
            orders.append(position)
    return orders


def solve(
    people: Sequence[str], clues: Sequence[Sequence[str]], question: Sequence[str]
) -> str | None:
    """Soru çifti [Q1, Q2] için önce/sonra/belirlenemez döndürür; ipuçları çelişkiliyse None."""
    orders = consistent_orders(people, clues)
    if not orders:
        return None  # hiçbir sıralama bütün ipuçlarına uymuyor: çelişki
    q1, q2 = question
    if all(order[q1] < order[q2] for order in orders):
        return BEFORE
    if all(order[q1] > order[q2] for order in orders):
        return AFTER
    # Bazı uyan sıralamalarda Q1 önde, bazılarında arkada: ipuçları karar vermeye yetmiyor.
    return UNDETERMINED


def redundant_clues(people: Sequence[str], clues: Sequence[Sequence[str]]) -> list[list[str]]:
    """Diğer ipuçlarından zaten çıkan (gereksiz) ipuçlarını döndürür."""
    redundant = []
    for i, clue in enumerate(clues):
        others = [other for j, other in enumerate(clues) if j != i]
        # Bu ipucu olmadan da solve "X, Y'den önce" diyorsa ipucu yeni bilgi vermiyor.
        if solve(people, others, clue) == BEFORE:
            redundant.append(list(clue))
    return redundant
