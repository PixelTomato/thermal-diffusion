from time import perf_counter

import numpy as np
import pygame
import pygame.freetype

WIDTH = 1080 // 2
HEIGHT = 720 // 2
SCALE = 2

AMBIENT_TEMP = 293.15
THERMAL_DIFF = 1.17e-5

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
    mouse_x = max(1, min(mouse_x // SCALE, WIDTH - 2))
    mouse_y = max(1, min(mouse_y // SCALE, HEIGHT - 2))

    if pygame.mouse.get_pressed()[0]:
        grid[mouse_x, mouse_y] = 3310.0
    elif pygame.mouse.get_pressed()[2]:
        grid[mouse_x, mouse_y] = 0.0

    set_debug("mouse temp", grid[mouse_x, mouse_y], "K")

    end_timer("input")


def simulate(grid):
    start_timer("simulation")

    width, height = grid.shape

    grid[1 : width - 1, 1 : height - 1] = (
        grid[2 : width - 0, 2 : height - 0]
        + grid[1 : width - 1, 2 : height - 0]
        + grid[0 : width - 2, 2 : height - 0]
        + grid[2 : width - 0, 1 : height - 1]
        + grid[1 : width - 1, 1 : height - 1]
        + grid[0 : width - 2, 1 : height - 1]
        + grid[2 : width - 0, 0 : height - 2]
        + grid[1 : width - 1, 0 : height - 2]
        + grid[0 : width - 2, 0 : height - 2]
    ) / 9

    end_timer("simulation")


def render(screen, grid, grid_surf):
    start_timer("render")

    pixels = pygame.surfarray.pixels3d(grid_surf)

    red = grid + 100
    green = np.sqrt(grid) * 2 + 100
    blue = np.sqrt(grid) + 100

    pixels[:, :, 0] = red.clip(0, 255)
    pixels[:, :, 1] = green.clip(0, 255)
    pixels[:, :, 2] = blue.clip(0, 255)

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


def main():
    pygame.init()

    pygame.display.set_caption("Thermal Propagation")

    screen = pygame.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE), 0, 0, 0, True)

    font = pygame.freetype.SysFont("consolas, menlo, ubuntumono, monospace", 12)

    grid_surf = pygame.Surface((WIDTH, HEIGHT))

    grid = np.ones(shape=(WIDTH, HEIGHT)) * 20.0

    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        set_debug("fps", clock.get_fps())

        inputs(grid)

        simulate(grid)

        render(screen, grid, grid_surf)

        debug(screen, font)

        pygame.display.flip()

        clock.tick()

    pygame.quit()


if __name__ == "__main__":
    main()
