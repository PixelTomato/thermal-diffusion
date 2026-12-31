from contextlib import contextmanager
from time import perf_counter

import numpy as np
import pygame
import pygame.freetype

WIDTH = 1080 // 2
HEIGHT = 720 // 2
SCALE = 2

AMBIENT_TEMP = 293.15
FOURIER = 0.125
MAX_TEMP = 4000.0
TOOL_SIZE = 2

debug_items = {}


@contextmanager
def debug_timer(name):
    start = perf_counter()

    yield

    debug_items[name] = [(perf_counter() - start) * 1000.0, "ms"]


def debug_value(name, value, unit=""):
    debug_items[name] = [value, unit]


def inputs(grid):
    with debug_timer("input"):
        x, y = pygame.mouse.get_pos()
        x = max(TOOL_SIZE, min(x // SCALE, WIDTH - TOOL_SIZE - 1))
        y = max(TOOL_SIZE, min(y // SCALE, HEIGHT - TOOL_SIZE - 1))

        pressed = pygame.mouse.get_pressed()

        if pressed[0] or pressed[2]:
            grid[x - TOOL_SIZE : x + TOOL_SIZE + 1, y - TOOL_SIZE : y + TOOL_SIZE + 1] = 3310.0 if pressed[0] else 0.0

        debug_value("mouse temp", grid[x, y], "K")


def simulate(front, back, temp):
    with debug_timer("simulation"):
        np.copyto(temp, front[2:, 1:-1])
        temp += front[:-2, 1:-1]
        temp += front[1:-1, 2:]
        temp += front[1:-1, :-2]
        temp -= 4.0 * back[1:-1, 1:-1]

        temp *= FOURIER
        np.add(front[1:-1, 1:-1], temp, out=back[1:-1, 1:-1])

        back[0, :] = back[1, :]
        back[-1, :] = back[-2, :]
        back[:, 0] = back[:, 1]
        back[:, -1] = back[:, -2]

    return back, front


def render(screen, front_grid, grid_surf, colormap):
    with debug_timer("render"):
        pixels = pygame.surfarray.pixels3d(grid_surf)
        pixels[:] = colormap[np.clip(front_grid, 0, MAX_TEMP).astype(np.uint32)]
        del pixels

    with debug_timer("scaling"):
        pygame.transform.scale_by(grid_surf, SCALE, screen)


def debug(screen, font):
    debug_rect = pygame.Rect(0, 0, 170, len(debug_items) * 16 + 4)
    debug_surf = pygame.Surface(debug_rect.size, pygame.SRCALPHA)
    pygame.draw.rect(debug_surf, (0, 0, 0, 128), debug_rect, border_radius=5)

    for y, (name, (value, unit)) in enumerate(debug_items.items()):
        font.render_to(debug_surf, (5, y * 16 + 5), f"{name}: {value:.3f} {unit}", (255, 255, 255))

    screen.blit(debug_surf, (5, 5))


def build_colormap():
    temps = np.arange(int(MAX_TEMP) + 1)
    colors = np.zeros((int(MAX_TEMP) + 1, 3))

    # chromacity via Tanner Helland
    t = np.maximum(temps, 1000.0) / 100.0

    colors[:, 0] = np.where(
        t <= 66.0,
        255.0,
        329.698727446 * np.maximum(t - 60.0, 1e-9) ** -0.1332047592,
    )

    colors[:, 1] = np.where(
        t <= 66.0,
        99.4708025861 * np.log(t) - 161.1195681661,
        288.1221695283 * np.maximum(t - 60.0, 1e-9) ** -0.0755148492,
    )

    colors[:, 2] = np.where(
        t >= 66.0,
        255.0,
        np.where(
            t <= 19.0,
            0.0,
            138.5177312231 * np.log(np.maximum(t - 10.0, 1e-9)) - 305.0447927307,
        ),
    )

    colors = np.clip(colors, 0.0, 255.0)

    # brightness according to Draper point
    normalized = np.clip((temps - 750.0) / (1150.0 - 750.0), 0.0, 1.0)
    brightness = (normalized**2) * (3.0 - 2.0 * normalized)
    colors *= brightness[:, np.newaxis]

    # base color
    colors += 35.0

    return np.clip(colors, 0.0, 255.0).astype(np.uint8)


def main():
    pygame.init()

    pygame.display.set_caption("Thermal Propagation")

    screen = pygame.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))

    font = pygame.freetype.SysFont("consolas, menlo, ubuntumono, monospace", 12)

    grid_surf = pygame.Surface((WIDTH, HEIGHT))

    front_grid = np.full((WIDTH, HEIGHT), AMBIENT_TEMP, np.float32)
    back_grid = np.full_like(front_grid, AMBIENT_TEMP)
    temp_grid = np.zeros((WIDTH - 2, HEIGHT - 2), np.float32)

    colormap = build_colormap()

    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        debug_value("fps", clock.get_fps())

        inputs(front_grid)

        front_grid, back_grid = simulate(front_grid, back_grid, temp_grid)

        render(screen, front_grid, grid_surf, colormap)

        debug(screen, font)

        pygame.display.flip()

        clock.tick()

    pygame.quit()


if __name__ == "__main__":
    main()
