from cards import deal, poker_classification


def main():
    while True:
        player_count = input("Enter the number of players(2-10): ").strip().lower()
        if player_count in {"bye", "exit"}:
            break

        try:
            number_of_players = int(player_count)
        except ValueError:
            print("Please enter a valid number of players between 2 and 10.")
            continue

        if not 2 <= number_of_players <= 10:
            print("Please enter a valid number of players between 2 and 10.")
            continue

        for hand in deal(number_of_players, 5):
            cards = " ".join(str(card) for card in hand)
            classification = poker_classification(hand)
            print(f"{cards} is a {classification}")


if __name__ == "__main__":
    main()
