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
RUNWAY_TOP = GRASS_TOP + 20
RUNWAY_HEIGHT = 60
RUNWAY_EDGE_OFFSET = 26
RUNWAY_EDGE_SPACING = 74
RUNWAY_EDGE_THICKNESS = 3
RUNWAY_CENTER_SPACING = 90
RUNWAY_MARKING_WIDTH = 40
RUNWAY_MARKING_HEIGHT = 4
HUD_SPEED_Y = 20
SPEEDOMETER_BAR_Y = 42
FUEL_TEXT_Y = 55
FUEL_GAUGE_Y = 85
GAUGE_BACKGROUND_COLOR = (200, 200, 200)
GAUGE_FUEL_COLOR = (0, 180, 0)
DOWNWARD_ROTATION = -0.7
FUEL_CONSUMING_STATES = frozenset({
    "flying", "descending", "landing", "rising", "starting"
})
AIRBORNE_STATES = frozenset({
    "flying", "descending", "landing", "rising", "falling"
})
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
    "refuel": "Press R to refuel or RIGHT to start",
    "no_fuel": "No fuel - press R to refuel",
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
        def rotate_points(points):
            if self.rotation == 0:
                rotated = points
            else:
                cosine = math.cos(self.rotation)
                sine = math.sin(self.rotation)
                rotated = [
                    (x * cosine - y * sine, x * sine + y * cosine)
                    for x, y in points
                ]
            return [(WIDTH // 2 + 4*x, self.y - 4*y) for x, y in rotated]

        fuselage = [(-18, 0), (-14, -5), (8, -5), (18, 0),
                    (8, 5), (-14, 5)]
        wing = [(-7, -4), (5, -16), (10, -16), (7, -4),
                (10, 4), (5, 16), (-7, 4)]
        tail = [(-14, -4), (-20, -10), (-17, -10), (-11, -4)]
        windows = [(2, -2), (5, -2), (7, 0), (5, 2), (2, 2)]

        pygame.draw.polygon(screen, self.color, rotate_points(fuselage))
        pygame.draw.polygon(screen, (45, 95, 165), rotate_points(wing))
        pygame.draw.polygon(screen, (210, 145, 40), rotate_points(tail))
        pygame.draw.polygon(screen, (190, 230, 255), rotate_points(windows))

    def crash(self):
        """Stop the plane at ground level and mark it as crashed."""
        self.state = "crashed"
        self.color = CRASH_COLOR
        self.speed = 0
        self.y = GROUND_LEVEL

    def refuel(self):
        """Add fuel, never increasing the plane's fuel above the maximum."""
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
        self.update_fuel()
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

    def update_fuel(self):
        """Burn fuel and change state when the fuel supply is exhausted."""
        if self.state in FUEL_CONSUMING_STATES:
            self.fuel = max(0, self.fuel - FUEL_BURN_RATE)
        if self.fuel == 0:
            if self.state in AIRBORNE_STATES:
                self.state = "falling"
                self.rotation = DOWNWARD_ROTATION
            elif self.state == "starting":
                self.speed = 0
                self.state = "stopped"


plane = Plane(0, y=CRUISING_ALTITUDE)


def draw_tree(x, y):
    pygame.draw.rect(screen, (139, 69, 19), (x-6, y-28, 12, 28))
    pygame.draw.polygon(screen, (20, 110, 70), [
        (x-32, y-20), (x+32, y-20), (x, y-88)])
    pygame.draw.polygon(screen, (30, 145, 85), [
        (x-25, y-38), (x+25, y-38), (x, y-105)])
    pygame.draw.polygon(screen, (55, 175, 95), [
        (x-18, y-58), (x+18, y-58), (x, y-118)])


def draw_cloud(x, y):
    pygame.draw.circle(screen, WHITE, (x-20, y-5), 20)
    pygame.draw.circle(screen, WHITE, (x, y+5), 20)
    pygame.draw.circle(screen, WHITE, (x+20, y-5), 20)
    pygame.draw.circle(screen, WHITE, (x, y-20), 20)


def draw_runway():
    # Runway surface
    pygame.draw.rect(screen, RUNWAY_COLOR,
                     (0, RUNWAY_TOP, WIDTH, RUNWAY_HEIGHT))

    # Runway edges
    pygame.draw.line(screen, WHITE,
                     (0, GRASS_TOP + RUNWAY_EDGE_OFFSET),
                     (WIDTH, GRASS_TOP + RUNWAY_EDGE_OFFSET),
                     RUNWAY_EDGE_THICKNESS)
    pygame.draw.line(screen, WHITE,
                     (0, GRASS_TOP + RUNWAY_EDGE_SPACING),
                     (WIDTH, GRASS_TOP + RUNWAY_EDGE_SPACING),
                     RUNWAY_EDGE_THICKNESS)

    # Center markings
    x = (-int(plane.x)) % RUNWAY_CENTER_SPACING
    while x < WIDTH:
        pygame.draw.rect(screen, WHITE,
                         (x, GROUND_LEVEL, RUNWAY_MARKING_WIDTH,
                          RUNWAY_MARKING_HEIGHT))
        x += RUNWAY_CENTER_SPACING


def draw_hud():
    speed_text = font.render(
        f"Speed: {int(plane.speed)}",
        True,
        BLACK
    )
    screen.blit(speed_text, (HUD_X, HUD_SPEED_Y))
    pygame.draw.rect(screen, GAUGE_BACKGROUND_COLOR,
                     (HUD_X, SPEEDOMETER_BAR_Y,
                      FUEL_GAUGE_WIDTH, FUEL_GAUGE_HEIGHT))
    speed_width = int(FUEL_GAUGE_WIDTH * plane.speed / MAX_PLANE_SPEED)
    pygame.draw.rect(screen, (60, 120, 220),
                     (HUD_X, SPEEDOMETER_BAR_Y,
                      speed_width, FUEL_GAUGE_HEIGHT))

    fuel_text = font.render(
        f"Fuel: {int(plane.fuel)}%",
        True,
        BLACK
    )
    screen.blit(fuel_text, (HUD_X, FUEL_TEXT_Y))

    pygame.draw.rect(screen, GAUGE_BACKGROUND_COLOR,
                     (HUD_X, FUEL_GAUGE_Y,
                      FUEL_GAUGE_WIDTH, FUEL_GAUGE_HEIGHT))
    pygame.draw.rect(
        screen,
        GAUGE_FUEL_COLOR,
        (HUD_X, FUEL_GAUGE_Y,
         int(FUEL_GAUGE_WIDTH * plane.fuel / MAX_FUEL),
         FUEL_GAUGE_HEIGHT)
    )


def draw_instructions():
    if plane.state == "stopped" and plane.fuel == 0:
        message = STATE_MESSAGES["no_fuel"]
    elif plane.state == "stopped" and plane.fuel < MAX_FUEL:
        message = STATE_MESSAGES["refuel"]
    else:
        message = STATE_MESSAGES[plane.state]

    text = font.render(message, True, BLACK)
    screen.blit(text, (20, 20))


def draw_scene():
    screen.fill(SKY_COLOR)
    pygame.draw.rect(screen, GRASS_COLOR, GRASS_RECTANGLE)

    # Clouds scroll across the sky same speed as trees.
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
