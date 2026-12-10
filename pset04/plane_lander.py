"""An animation of a plane landing, controlled by the user.

The plane begins in a flying state. The user presses the down arrow key to
start descending. When the plane is close to the ground, the user must
press the up arrow key to raise the nose, otherwise the plane will crash.
After the plane touches the ground, the user presses the down arrow key
to lower the nose. Then they must press the return key to start braking.
The plane will come to a stop. At this point, the user can press the right
arrow key to start the plane again. It will accelerate on the ground until
it is going fast enough, at which point the user presses the up arrow key
to take off. The plane will then rise to a cruising altitude and fly until
the user presses the down arrow key to start descending again.

Enhancements:
1. A fuel gauge with a limited fuel supply.
2. A speedometer.
3. A runway with edge lines and scrolling center markings.
4. Scrolling clouds.
5. On-screen instructions that change with the plane's state.

When stopped, press R to add 25% fuel, up to the 100% fuel limit.
"""

import math
from dataclasses import dataclass
import pygame

WIDTH, HEIGHT = 1024, 600
SKY_COLOR = (135, 240, 255)
GRASS_COLOR = (128, 255, 100)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RUNWAY_COLOR = (60, 60, 60)
CRASH_COLOR = (255, 0, 0)
GRASS_HEIGHT = 100
GRASS_TOP = HEIGHT - GRASS_HEIGHT
GRASS_RECTANGLE = (0, GRASS_TOP, WIDTH, GRASS_HEIGHT)
GROUND_LEVEL = HEIGHT - (GRASS_HEIGHT // 2)
TREE_SPACING = 173
MAX_PLANE_SPEED = 23
CRUISING_ALTITUDE = 50
CLOUD_SPACING = 200
CLOUD_HEIGHTS = (150, 220)
CLOUD_HORIZONTAL_OFFSET = 100
MAX_FUEL = 100
FUEL_BURN_RATE = 0.02
REFUEL_AMOUNT = 25
FUEL_CONSUMING_STATES = frozenset({
    "flying", "descending", "landing", "rising", "starting"
})
AIRBORNE_STATES = frozenset({"flying", "descending", "rising"})
HUD_X = WIDTH - 180
FUEL_GAUGE_WIDTH = 150
FUEL_GAUGE_HEIGHT = 12

STATE_MESSAGES = {
    "flying": "Press DOWN to descend",
    "descending": "Press UP to raise the nose",
    "landing": "Landing...",
    "touching": "Press DOWN to lower the nose",
    "down": "Press ENTER to brake",
    "braking": "Braking...",
    "stopped": "Press RIGHT to start",
    "starting": "Accelerating... Press UP to take off",
    "rising": "Climbing...",
    "falling": "Out of fuel - falling",
    "crashed": "CRASHED!",
}

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Plane Landing")

clock = pygame.time.Clock()

# Fonts for on-screen text
font = pygame.font.SysFont("Arial", 20, bold=True)


@dataclass
class Plane:
    x: float
    y: float
    state: str = "flying"
    speed: float = MAX_PLANE_SPEED
    fuel: float = MAX_FUEL
    rotation: float = 0
    color: tuple[int, int, int] = (100, 100, 100)

    def draw(self):
        base_coords = [
            (-16, 0), (-13, 2), (-15, 7), (-12, 7), (-8, 2), (-1, 2),
            (-6, 6), (-5, 6), (8, 2), (16, 2), (19, -2), (8, -2),
            (-5, -8), (-6, -8), (-1, -2), (-13, -2)]
        rotated = base_coords if self.rotation == 0 else [
            (x * math.cos(self.rotation) - y * math.sin(self.rotation),
             x * math.sin(self.rotation) + y * math.cos(self.rotation))
            for x, y in base_coords]
        coords = [(WIDTH//2 + 4*x, self.y - 4*y) for x, y in rotated]
        pygame.draw.polygon(screen, self.color, coords)

    def crash(self):
        self.state = "crashed"
        self.color = CRASH_COLOR
        self.speed = 0
        self.y = GROUND_LEVEL

    def refuel(self):
        if self.state == "stopped":
            self.fuel = min(MAX_FUEL, self.fuel + REFUEL_AMOUNT)

    # The states are:
    #
    # "flying"     : the plane is in the air at the cruising altitude,
    #                moving forward. The user can press the down arrow
    #                key to start descending.
    # "descending" : the plane is descending towards the ground, facing
    #                downwards. The user can press the up arrow key to
    #                raise the nose and start landing. If they raise the
    #                nose too early, the plane will start rising again.
    #                If they raise the nose too late, the plane will
    #                crash. Raising it just right will put the plane
    #                in the "landing" state.
    # "landing"    : the plane has just brought the nose up, right above
    #                the ground, and is still going down. When it hits
    #                the ground, it will be in the "touching" state.
    # "touching"   : the plane has just touched the ground, and is
    #                still moving forward with the nose up. The user
    #                can press the down arrow key to lower the nose,
    #                but it will still be moving forward fast.
    # "down"       : the user has just lowered the nose so all wheels
    #                are on the ground and the plane is moving
    #                forward. The user needs to press the Return key
    #                here to start braking.
    # "braking"    : the plane is on the ground, decelerating. When
    #                it comes to a stop, it will be in the "stopped"
    #                state.
    # "stopped"    : the plane has come to a stop on the ground.
    #                In the stopped state, the user can press the right
    #                arrow key to start the plane moving again.
    # "starting"   : the plane is starting to move on the ground, and
    #                the user can press the up arrow key to take off.
    # "rising"     : the plane is rising after touching down. It will
    #                keep rising until it reaches the cruising altitude
    #                in which case it will automatically level off and
    #                return to the "flying" state.
    # "falling"    : the plane has run out of fuel and is falling.
    # "crashed"    : the plane has crashed and is no longer moving.

    def move(self):
        if self.state != "stopped":
            self.x += self.speed % TREE_SPACING
        if self.state == "flying":
            pass
        elif self.state == "descending":
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.crash()
        elif self.state == "landing":
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.state = "touching"
                self.y = GROUND_LEVEL
        elif self.state == "touching":
            pass
        elif self.state == "down":
            pass
        elif self.state == "braking":
            self.speed -= 0.1
            if self.speed <= 0:
                self.speed = 0
                self.state = "stopped"
        elif self.state == "starting":
            self.y = GROUND_LEVEL
            self.speed += 0.1
            if self.speed >= MAX_PLANE_SPEED:
                self.speed = MAX_PLANE_SPEED
        elif self.state == "rising":
            self.y -= self.speed * 0.1
            if self.y <= CRUISING_ALTITUDE:
                self.y = CRUISING_ALTITUDE
                self.state = "flying"
                self.rotation = 0
        elif self.state == "falling":
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.crash()
        if self.state in FUEL_CONSUMING_STATES:
            self.fuel = max(0, self.fuel - FUEL_BURN_RATE)
        if self.fuel == 0 and self.state in AIRBORNE_STATES:
            self.state = "falling"
        elif self.fuel == 0 and self.state == "starting":
            self.speed = 0
            self.state = "stopped"


plane = Plane(0, y=CRUISING_ALTITUDE)


def draw_tree(x, y):
    pygame.draw.rect(screen, (139, 69, 19), (x-5, y-20, 10, 20))
    pygame.draw.polygon(screen, (0, 128, 0), [
        (x-30, y-20), (x+30, y-20), (x, y-100)])


def draw_cloud(x, y):
    pygame.draw.circle(screen, WHITE, (x-20, y-5), 20)
    pygame.draw.circle(screen, WHITE, (x, y+5), 20)
    pygame.draw.circle(screen, WHITE, (x+20, y-5), 20)
    pygame.draw.circle(screen, WHITE, (x, y-20), 20)


def draw_runway():
    # Runway surface
    pygame.draw.rect(screen, RUNWAY_COLOR,
                     (0, GRASS_TOP + 20, WIDTH, 60))

    # Runway edges
    pygame.draw.line(screen, WHITE,
                     (0, GRASS_TOP + 26),
                     (WIDTH, GRASS_TOP + 26), 3)
    pygame.draw.line(screen, WHITE,
                     (0, GRASS_TOP + 74),
                     (WIDTH, GRASS_TOP + 74), 3)

    # Center markings
    x = (-int(plane.x)) % 90
    while x < WIDTH:
        pygame.draw.rect(screen, WHITE, (x, GROUND_LEVEL, 40, 4))
        x += 90


def draw_hud():
    speed_text = font.render(
        f"Speed: {int(plane.speed)}",
        True,
        BLACK
    )
    screen.blit(speed_text, (HUD_X, 20))

    fuel_text = font.render(
        f"Fuel: {int(plane.fuel)}%",
        True,
        BLACK
    )
    screen.blit(fuel_text, (HUD_X, 55))

    pygame.draw.rect(screen, (200, 200, 200),
                     (HUD_X, 85, FUEL_GAUGE_WIDTH, FUEL_GAUGE_HEIGHT))
    pygame.draw.rect(
        screen,
        (0, 180, 0),
        (HUD_X, 85, int(FUEL_GAUGE_WIDTH * plane.fuel / MAX_FUEL),
         FUEL_GAUGE_HEIGHT)
    )


def draw_instructions():
    message = STATE_MESSAGES[plane.state]
    if plane.state == "stopped" and plane.fuel < MAX_FUEL:
        message = "Press R to refuel or RIGHT to start"

    text = font.render(message, True, BLACK)
    screen.blit(text, (20, 20))


def draw_scene():
    screen.fill(SKY_COLOR)
    pygame.draw.rect(screen, GRASS_COLOR, GRASS_RECTANGLE)

    # Clouds scroll across the sky without growing the draw loop.
    x = -int(plane.x % CLOUD_SPACING)
    while x < WIDTH:
        draw_cloud(x, CLOUD_HEIGHTS[0])
        draw_cloud(x + CLOUD_HORIZONTAL_OFFSET, CLOUD_HEIGHTS[1])
        x += CLOUD_SPACING

    x = -int(plane.x % TREE_SPACING)
    while x < WIDTH:
        draw_tree(x, GRASS_TOP)
        x += TREE_SPACING

    draw_runway()
    draw_hud()
    plane.draw()
    draw_instructions()
    plane.move()
    clock.tick(60)
    pygame.display.flip()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.display.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN and plane.state == "flying":
                plane.rotation = -0.2
                plane.state = "descending"
            elif event.key == pygame.K_UP and plane.state == "descending":
                plane.rotation = 0.2
                if plane.y < GROUND_LEVEL - 100:
                    plane.state = "rising"
                else:
                    plane.state = "landing"
            elif event.key == pygame.K_DOWN and plane.state == "touching":
                plane.rotation = 0
                plane.state = "down"
            elif event.key == pygame.K_RETURN and plane.state == "down":
                plane.state = "braking"
            elif event.key == pygame.K_RIGHT and plane.state == "stopped":
                plane.state = "starting"
            elif event.key == pygame.K_r and plane.state == "stopped":
                plane.refuel()
            elif event.key == pygame.K_UP and plane.state == "starting" \
                    and plane.speed == MAX_PLANE_SPEED:
                plane.rotation = 0.1
                plane.state = "rising"
    draw_scene()
