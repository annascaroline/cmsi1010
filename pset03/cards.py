from collections import Counter
from dataclasses import dataclass
from random import shuffle


@dataclass(frozen=True)
class Card:
    suit: str
    rank: int

    def __post_init__(self):
        if self.suit not in ("S", "H", "D", "C"):
            raise ValueError("suit must be one of 'S', 'H', 'D', 'C'")
        if self.rank not in range(1, 14):
            raise ValueError("rank must be an integer between 1 and 13")

    def __str__(self):
        suit_str = {"S": "♠", "H": "♥", "D": "♦", "C": "♣"}[self.suit]
        rank_str = {1: "A", 11: "J", 12: "Q", 13: "K"}.get(
            self.rank, str(self.rank))
        return f"{rank_str}{suit_str}"


def standard_deck():
    return [Card(suit, rank) for suit in "SHDC" for rank in range(1, 14)]


def shuffled_deck():
    cards = standard_deck()
    shuffle(cards)
    return cards


def deal_one_five_card_hand():
    deck = shuffled_deck()
    return set(deck[:5])


def deal(number_of_hands, cards_per_hand):
    if (
        not isinstance(number_of_hands, int)
        or not isinstance(cards_per_hand, int)
    ):
        raise TypeError("number_of_hands and cards_per_hand must be integers")
    if number_of_hands < 1 or cards_per_hand < 1:
        raise ValueError(
            "number_of_hands and cards_per_hand must be at least 1")
    if number_of_hands * cards_per_hand > 52:
        raise ValueError("cannot deal more than 52 cards")
    deck = shuffled_deck()
    hands = []
    for i in range(number_of_hands):
        start = i * cards_per_hand
        end = start + cards_per_hand
        hands.append(set(deck[start:end]))
    return hands


def poker_classification(hand):
    if not isinstance(hand, set):
        raise TypeError("hand must be a set")
    if len(hand) != 5:
        raise ValueError("hand must contain exactly five cards")
    if not all(isinstance(card, Card) for card in hand):
        raise TypeError("hand must contain only Card instances")

    ranks = [card.rank for card in hand]
    suits = [card.suit for card in hand]
    rank_counts = Counter(ranks)
    unique_ranks = set(ranks)
    is_flush = len(set(suits)) == 1
    royal_ranks = {1, 10, 11, 12, 13}
    is_royal_flush = is_flush and unique_ranks == royal_ranks
    is_straight = len(unique_ranks) == 5 and (
        max(ranks) - min(ranks) == 4
        or unique_ranks in (
            {1, 2, 3, 4, 5},
            royal_ranks,
        )
    )

    if is_straight and is_flush:
        if is_royal_flush:
            return "Royal Flush"
        return "Straight Flush"
    if is_flush:
        return "Flush"
    if is_straight:
        return "Straight"

    counts = sorted(rank_counts.values())
    if counts == [1, 4]:
        return "Four of a Kind"
    if counts == [2, 3]:
        return "Full House"
    if counts == [1, 1, 3]:
        return "Three of a Kind"
    if counts == [1, 2, 2]:
        return "Two Pair"
    if counts == [1, 1, 1, 2]:
        return "One Pair"
    return "High Card"
