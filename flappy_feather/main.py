
import pygame
import random
import urllib.request
import json
from datetime import datetime

pygame.init()

# Window settings
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Feather")

clock = pygame.time.Clock()

# Colors
SKY = (155, 215, 240)
GREEN = (80, 180, 90)
DARK_GREEN = (45, 130, 65)
YELLOW = (255, 215, 70)
ORANGE = (245, 145, 40)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
BROWN = (130, 85, 50)

# Fonts
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 72)
small_font = pygame.font.Font(None, 25)

# Game settings
BIRD_X = 150
BIRD_RADIUS = 20
BIRD_SPEED = 5

PIPE_WIDTH = 75
PIPE_GAP = 185
PIPE_SPEED = 4
PIPE_INTERVAL = 1500

GROUND_HEIGHT = 45


def get_random_quote():
    """Fetch a random quote from The Quotes Hub API."""

    url = "https://thequoteshub.com/api/quotes/random"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "FlappyFeather/1.0"}
        )

        with urllib.request.urlopen(request, timeout=4) as response:
            data = json.loads(response.read().decode("utf-8"))

        quote_data = data.get("quote", {})

        quote = quote_data.get("text", "Keep flying!")
        author = quote_data.get("author", "Unknown")

        return quote, author

    except Exception:
        return (
            "The sky is not the limit. Your mind is.",
            "Unknown"
        )


def save_score(score):
    """Append the date, time, and score to scores.txt."""

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("scores.txt", "a") as file:
        file.write(f"{current_time} - Score: {score}\n")


def create_pipe():
    """Create a pair of pipes with a random gap."""

    gap_top = random.randint(100, HEIGHT - GROUND_HEIGHT - PIPE_GAP - 100)

    return {
        "x": WIDTH,
        "gap_top": gap_top,
        "passed": False
    }


def draw_bird(y):
    """Draw the bird."""

    pygame.draw.circle(screen, YELLOW, (BIRD_X, int(y)), BIRD_RADIUS)

    # Wing
    pygame.draw.ellipse(
        screen,
        ORANGE,
        (BIRD_X - 13, int(y) - 5, 18, 12)
    )

    # Eye
    pygame.draw.circle(
        screen,
        WHITE,
        (BIRD_X + 8, int(y) - 7),
        6
    )

    pygame.draw.circle(
        screen,
        BLACK,
        (BIRD_X + 10, int(y) - 7),
        3
    )

    # Beak
    pygame.draw.polygon(
        screen,
        ORANGE,
        [
            (BIRD_X + 17, int(y)),
            (BIRD_X + 30, int(y) + 4),
            (BIRD_X + 17, int(y) + 8)
        ]
    )


def draw_pipe(pipe):
    """Draw the top and bottom pipes."""

    x = int(pipe["x"])
    gap_top = pipe["gap_top"]
    gap_bottom = gap_top + PIPE_GAP

    # Top pipe
    pygame.draw.rect(
        screen,
        GREEN,
        (x, 0, PIPE_WIDTH, gap_top)
    )

    pygame.draw.rect(
        screen,
        DARK_GREEN,
        (x, gap_top - 15, PIPE_WIDTH, 15)
    )

    # Bottom pipe
    pygame.draw.rect(
        screen,
        GREEN,
        (
            x,
            gap_bottom,
            PIPE_WIDTH,
            HEIGHT - GROUND_HEIGHT - gap_bottom
        )
    )

    pygame.draw.rect(
        screen,
        DARK_GREEN,
        (x, gap_bottom, PIPE_WIDTH, 15)
    )


def circle_hits_rect(cx, cy, radius, rect):
    """Check whether the bird hits a pipe."""

    closest_x = max(rect.left, min(cx, rect.right))
    closest_y = max(rect.top, min(cy, rect.bottom))

    distance_x = cx - closest_x
    distance_y = cy - closest_y

    return (
        distance_x ** 2 + distance_y ** 2
        < radius ** 2
    )


def check_collision(y, pipes):
    """Check collision with pipes or screen boundaries."""

    if y - BIRD_RADIUS <= 0:
        return True

    if y + BIRD_RADIUS >= HEIGHT - GROUND_HEIGHT:
        return True

    bird_y = int(y)

    for pipe in pipes:
        x = int(pipe["x"])
        gap_top = pipe["gap_top"]
        gap_bottom = gap_top + PIPE_GAP

        top_rect = pygame.Rect(
            x, 0, PIPE_WIDTH, gap_top
        )

        bottom_rect = pygame.Rect(
            x,
            gap_bottom,
            PIPE_WIDTH,
            HEIGHT - GROUND_HEIGHT - gap_bottom
        )

        if circle_hits_rect(BIRD_X, bird_y, BIRD_RADIUS, top_rect):
            return True

        if circle_hits_rect(BIRD_X, bird_y, BIRD_RADIUS, bottom_rect):
            return True

    return False


def draw_background():
    """Draw the background and ground."""

    screen.fill(SKY)

    # Clouds
    pygame.draw.circle(screen, WHITE, (120, 100), 25)
    pygame.draw.circle(screen, WHITE, (150, 90), 30)
    pygame.draw.circle(screen, WHITE, (180, 105), 25)

    pygame.draw.circle(screen, WHITE, (480, 170), 25)
    pygame.draw.circle(screen, WHITE, (510, 160), 30)
    pygame.draw.circle(screen, WHITE, (540, 175), 25)

    # Ground
    pygame.draw.rect(
        screen,
        BROWN,
        (0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT)
    )


def draw_game_over(score, quote, author):
    """Display the game over screen."""

    screen.fill(SKY)

    title = big_font.render("GAME OVER!", True, BLACK)
    screen.blit(
        title,
        (WIDTH // 2 - title.get_width() // 2, 100)
    )

    score_text = font.render(
        f"Final Score: {score}",
        True,
        BLACK
    )

    screen.blit(
        score_text,
        (WIDTH // 2 - score_text.get_width() // 2, 200)
    )

    quote_label = font.render("A quote for your journey:", True, BLACK)

    screen.blit(
        quote_label,
        (WIDTH // 2 - quote_label.get_width() // 2, 275)
    )

    # Wrap quote across multiple lines
    words = quote.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + " " + word if current_line else word

        if small_font.size(test_line)[0] < WIDTH - 100:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    for i, line in enumerate(lines):
        quote_text = small_font.render(line, True, BLACK)

        screen.blit(
            quote_text,
            (
                WIDTH // 2 - quote_text.get_width() // 2,
                330 + i * 30
            )
        )

    author_text = small_font.render(
        f"- {author}",
        True,
        DARK_GREEN
    )

    screen.blit(
        author_text,
        (
            WIDTH // 2 - author_text.get_width() // 2,
            330 + len(lines) * 30 + 10
        )
    )

    restart_text = font.render(
        "Press R to play again",
        True,
        BLACK
    )

    quit_text = font.render(
        "Press Q to quit",
        True,
        BLACK
    )

    screen.blit(
        restart_text,
        (WIDTH // 2 - restart_text.get_width() // 2, 490)
    )

    screen.blit(
        quit_text,
        (WIDTH // 2 - quit_text.get_width() // 2, 530)
    )


def reset_game():
    """Reset all game variables."""

    return {
        "bird_y": HEIGHT // 2,
        "pipes": [create_pipe()],
        "score": 0,
        "last_pipe_time": pygame.time.get_ticks(),
        "game_over": False,
        "quote": "",
        "author": ""
    }


# Start game
game = reset_game()

running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if game["game_over"]:

                if event.key == pygame.K_r:
                    game = reset_game()

                elif event.key == pygame.K_q:
                    running = False

    if not game["game_over"]:

        keys = pygame.key.get_pressed()

        # Move bird with arrow keys
        if keys[pygame.K_UP]:
            game["bird_y"] -= BIRD_SPEED

        if keys[pygame.K_DOWN]:
            game["bird_y"] += BIRD_SPEED

        # Create new pipes
        current_time = pygame.time.get_ticks()

        if current_time - game["last_pipe_time"] > PIPE_INTERVAL:
            game["pipes"].append(create_pipe())
            game["last_pipe_time"] = current_time

        # Move pipes
        for pipe in game["pipes"]:
            pipe["x"] -= PIPE_SPEED

            # Count pipes successfully passed
            if (
                not pipe["passed"]
                and pipe["x"] + PIPE_WIDTH < BIRD_X
            ):
                game["score"] += 1
                pipe["passed"] = True

        # Remove pipes that leave the screen
        game["pipes"] = [
            pipe for pipe in game["pipes"]
            if pipe["x"] + PIPE_WIDTH > 0
        ]

        # Check collisions
        if check_collision(game["bird_y"], game["pipes"]):

            game["game_over"] = True

            # Fetch quote and save score only once
            game["quote"], game["author"] = get_random_quote()
            save_score(game["score"])

    # Draw everything
    if not game["game_over"]:

        draw_background()

        for pipe in game["pipes"]:
            draw_pipe(pipe)

        draw_bird(game["bird_y"])

        score_text = font.render(
            f"Score: {game['score']}",
            True,
            BLACK
        )

        screen.blit(score_text, (20, 20))

    else:

        draw_game_over(
            game["score"],
            game["quote"],
            game["author"]
        )

    pygame.display.flip()


pygame.quit()
