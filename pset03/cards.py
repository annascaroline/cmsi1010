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
    if number_of_hands < 1 or cards_per_hand < 1:
        raise ValueError
    if not (isinstance(number_of_hands, int) and isinstance(cards_per_hand, int)):
        raise TypeError
    if number_of_hands*cards_per_hand > 52:
        raise ValueError
    deck = shuffled_deck()
    hands = []
    for i in range(number_of_hands):
        start = i * cards_per_hand
        end = start + cards_per_hand
        hands.append(set(deck[start:end]))
    return hands


def poker_classification(hand):
    # Returns a string describing the poker hand. First, validate the input
    # to make sure it is a set of 5 cards, and raise the appropriate error
    # (TypeError or ValueError) if necessary.
    #
    # Then return one of the following strings:
    # "High Card", "One Pair", "Two Pair", "Three of a Kind",
    # "Straight", "Flush", "Full House", "Four of a Kind",
    # "Straight Flush", "Royal Flush"
    #
    # Make sure to remove this comment and the pass statement below
    # before submitting.
    if not isinstance(hand, set):
        raise TypeError
    if len(hand) != 5:
        raise ValueError
    ranks = [card.rank for card in hand]
    suits = [card.suit for card in hand]
    is_flush = len(set(suits)) == 1
    is_straight = set(ranks) == {10, 11, 12, 13, 1}
    if is_flush and set(ranks) == {1, 10, 11, 12, 13}:
        return "Royal Flush"
    if is_flush and len(set(ranks)) == 5:
        sorted_ranks = sorted(set(ranks))
        if sorted_ranks[4] - sorted_ranks[0] == 4:
            return "Straight Flush"
    if len(set(ranks)) == 5:
        sorted_ranks = sorted(set(ranks))
        if sorted_ranks[4] - sorted_ranks[0] == 4 or is_straight:
            return "Straight"
    if is_flush:
        return "Flush"
    for rank in ranks:
        if ranks.count(rank) == 4:
            return "Four of a Kind"
    if len(set(ranks)) == 2:
        for rank in ranks:
            if ranks.count(rank) == 3:
                return "Full House"
    if len(set(ranks)) == 3:
        for rank in ranks:
            if ranks.count(rank) == 3:
                return "Three of a Kind"
    pair = 0
    for rank in set(ranks):
        if ranks.count(rank) == 2:
            pair = pair + 1
    if pair == 2:
        return "Two Pair"
    if pair == 1:
        return "One Pair"
    else:
        return "High Card"
