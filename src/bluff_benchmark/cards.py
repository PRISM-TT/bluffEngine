RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")


def count_rank(hand: list[dict], rank: str) -> int:
    return sum(card.get("rank") == rank for card in hand)
