import random

templates = [
    {
        "text": "A :adjective ghost is behind you!",
        "author": "annascaroline",
    },
    {
        "text": "Some :adjective :creature with a :weapon is eating :dessert.",
        "author": "annascaroline",
    },
    {
        "text": "Look! A :adjective :creature wants to :verb a :noun in :place.",
        "author": "annascaroline",
    },
    {
        "text": "A :adjective witch did a :verb with a :object.",
        "author": "annascaroline",
    },
    {
        "text": "You are alone in a :place. Beware of the :adjective :creature!",
        "author": "annascaroline",
    },
    {
        "text": "A :adjective :creature stole my :object during the :noun.",
        "author": "annascaroline",
    },
    {
        "text": "I found a :adjective :object hiding inside my :place.",
        "author": "annascaroline",
    },
    {
        "text": "The :creature challenged me to a :adjective :noun.",
        "author": "annascaroline",
    },
    {
        "text": "Never trust a :adjective :creature carrying a :object.",
        "author": "annascaroline",
    },
    {
        "text": "At midnight, the :creature began to :verb inside the :place.",
        "author": "annascaroline",
    },
]

yes_answers = {"yes", "y", "sí", "si", "oui", "yup", "bet", "yeah"}

while True:
    current_template = random.choice(templates)
    text = current_template["text"]
    author = current_template["author"]

    for word in text.split():
        if word.startswith(":"):
            placeholder = word[1:].rstrip(".,!?;:")
            punctuation = word[1 + len(placeholder):]
            article = "an" if placeholder[0].lower() in "aeiou" else "a"
            while True:
                answer = input(f"Please enter {article} {placeholder}: ").strip()
                if 0 < len(answer) <= 30:
                    text = text.replace(word, answer + punctuation, 1)
                    break
                else:
                    print("Please enter a response from 1 to 30 characters.")
    print(text)
    print()
    print(f"Story by: {author}")
    print()
    print()
    play_again = input("Would you like to play again? ").lower().strip()
    if play_again not in yes_answers:
        print("Thanks for playing!")
        break
