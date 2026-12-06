"""solve ve consistent_orders için elle hesaplanmış örneklerle testler."""

from src.solver import consistent_orders, redundant_clues, solve


def test_chain_is_determined() -> None:
    """Zincir Burcu < Ali < Cem < Deniz: Deniz, Ali'den sonra gelir."""
    people = ["Ali", "Burcu", "Cem", "Deniz"]
    clues = [["Burcu", "Ali"], ["Ali", "Cem"], ["Cem", "Deniz"]]
    assert len(consistent_orders(people, clues)) == 1
    assert solve(people, clues, ["Deniz", "Ali"]) == "sonra"


def test_branch_is_undetermined() -> None:
    """Dal: Ali ve Burcu ikisi de Cem'den önce, ama aralarındaki sıra bilinmiyor."""
    people = ["Ali", "Burcu", "Cem", "Deniz"]
    clues = [["Burcu", "Cem"], ["Ali", "Cem"], ["Cem", "Deniz"]]
    assert len(consistent_orders(people, clues)) == 2
    assert solve(people, clues, ["Ali", "Burcu"]) == "belirlenemez"


def test_contradiction_returns_none() -> None:
    """A, B'den önce ve B, A'dan önce aynı anda olamaz."""
    assert consistent_orders(["A", "B"], [["A", "B"], ["B", "A"]]) == []
    assert solve(["A", "B"], [["A", "B"], ["B", "A"]], ["A", "B"]) is None


def test_three_person_chain_both_directions() -> None:
    """A < B < C zincirinde soru yönü değişince cevap da değişir."""
    people = ["A", "B", "C"]
    clues = [["A", "B"], ["B", "C"]]
    assert solve(people, clues, ["C", "A"]) == "sonra"
    assert solve(people, clues, ["A", "C"]) == "önce"


def test_disconnected_is_undetermined() -> None:
    """A < B ve C < D birbirine bağlı değil; A ile C karşılaştırılamaz."""
    people = ["A", "B", "C", "D"]
    clues = [["A", "B"], ["C", "D"]]
    assert solve(people, clues, ["A", "C"]) == "belirlenemez"


def test_redundant_clues() -> None:
    """A<B ve B<C varken A<C gereksizdir; zincirin halkaları gereksiz değildir."""
    people = ["A", "B", "C"]
    assert redundant_clues(people, [["A", "B"], ["B", "C"], ["A", "C"]]) == [["A", "C"]]
    assert redundant_clues(people, [["A", "B"], ["B", "C"]]) == []
