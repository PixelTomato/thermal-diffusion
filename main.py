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
MOUSE_SIZE = 2

debug_items = {}


def start_timer(name):
    debug_items[name] = [perf_counter(), "ms"]


def end_timer(name):
    debug_items[name][0] = (perf_counter() - debug_items[name][0]) * 1000.0


def set_debug(name, value, unit=""):
    debug_items[name] = [value, unit]


def inputs(grid):
    start_timer("input")

    mouse_x, mouse_y = pygame.mouse.get_pos()
    mouse_x = max(2, min(mouse_x // SCALE, WIDTH - 3))
    mouse_y = max(2, min(mouse_y // SCALE, HEIGHT - 3))

    if pygame.mouse.get_pressed()[0]:
        grid[mouse_x - 2 : mouse_x + 3, mouse_y - 2 : mouse_y + 3] = 3310.0
    elif pygame.mouse.get_pressed()[2]:
        grid[mouse_x - 2 : mouse_x + 3, mouse_y - 2 : mouse_y + 3] = 0.0

    set_debug("mouse temp", grid[mouse_x, mouse_y], "K")

    end_timer("input")


def simulate(front, back, temp, clock):
    start_timer("simulation")

    np.copyto(temp, front[2:, 1:-1])
    temp += front[:-2, 1:-1]
    temp += front[1:-1, 2:]
    temp += front[1:-1, :-2]
    temp -= 4.0 * back[1:-1, 1:-1]

    temp *= 0.125
    np.add(front[1:-1, 1:-1], temp, out=back[1:-1, 1:-1])

    back[0, :] = back[1, :]
    back[-1, :] = back[-2, :]
    back[:, 0] = back[:, 1]
    back[:, -1] = back[:, -2]

    end_timer("simulation")

    return back, front


def render(screen, front_grid, grid_surf, colormap):
    start_timer("render")

    pixels = pygame.surfarray.pixels3d(grid_surf)
    pixels[:] = colormap[np.clip(front_grid, 0, MAX_TEMP).astype(np.uint32)]
    del pixels

    end_timer("render")

    start_timer("scaling")
    pygame.transform.scale_by(grid_surf, SCALE, screen)
    end_timer("scaling")


def debug(screen, font):
    debug_rect = pygame.Rect(0, 0, 170, len(debug_items) * 16 + 4)
    debug_surf = pygame.Surface(debug_rect.size, pygame.SRCALPHA)
    pygame.draw.rect(debug_surf, (0, 0, 0, 128), debug_rect, border_radius=5)

    y = 5
    for name, value in debug_items.items():
        font.render_to(debug_surf, (5, y), f"{name}: {value[0]:.3f} {value[1]}", (255, 255, 255))
        y += 16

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

    # brightness according to draper point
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

        set_debug("fps", clock.get_fps())

        inputs(front_grid)

        front_grid, back_grid = simulate(front_grid, back_grid, temp_grid, clock)

        render(screen, front_grid, grid_surf, colormap)

        debug(screen, font)

        pygame.display.flip()

        clock.tick()

    pygame.quit()


if __name__ == "__main__":
    main()
