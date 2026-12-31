from math import sqrt
from time import perf_counter

import numpy as np
import pygame
import pygame.freetype

WIDTH = 1080 // 2
HEIGHT = 720 // 2
SCALE = 2

timers = {}


def start_timer(name):
    timers[name] = perf_counter()


def end_timer(name):
    timers[name] = perf_counter() - timers[name]


def get_timer(name):
    return round(timers[name] * 1000, 3)


def get_color(temp):
    return (max(0, min(255, temp + 100)), max(0, min(255, sqrt(temp) * 2 + 100)), max(0, min(255, sqrt(temp) + 100)))


def inputs(grid):
    start_timer("input")
    mouse_x, mouse_y = pygame.mouse.get_pos()

    mouse_x = max(0, min(mouse_x // SCALE, WIDTH - 1))
    mouse_y = max(0, min(mouse_y // SCALE, HEIGHT - 1))

    if pygame.mouse.get_pressed()[0]:
        grid[mouse_x][mouse_y] += 10000
    elif pygame.mouse.get_pressed()[2]:
        grid[mouse_x][mouse_y] = 0
    end_timer("input")


def simulate(grid):
    start_timer("simulation")
    width = grid.shape[0]
    height = grid.shape[1]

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
    # starting method 32ish ms avg.
    start_timer("render")

    # for x in range(WIDTH):
    #     for y in range(HEIGHT):
    #         pygame.draw.rect(grid_view, get_color(grid[x][y]), (x, y, 1, 1))

    # new method 0.0-something ms avg.

    pixels = pygame.surfarray.pixels3d(grid_surf)

    # (max(0, min(255, temp + 100)), max(0, min(255, sqrt(temp) * 2 + 100)), max(0, min(255, sqrt(temp) + 100)))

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


def debug(screen, font, clock):
    font.render_to(screen, (5, 5), f"FPS: {round(clock.get_fps(), 2)}", (255, 255, 255))
    font.render_to(screen, (5, 30), f"Input: {get_timer('input')} ms", (255, 255, 255))
    font.render_to(screen, (5, 55), f"Simulation: {get_timer('simulation')} ms", (255, 255, 255))
    font.render_to(screen, (5, 80), f"Render: {get_timer('render')} ms", (255, 255, 255))
    font.render_to(screen, (5, 105), f"Scaling: {get_timer('scaling')} ms", (255, 255, 255))


def main():
    pygame.init()

    pygame.display.set_caption("Thermal Propagation")

    screen = pygame.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE), 0, 0, 0, True)

    font = pygame.freetype.SysFont("Arial", 24)

    grid_surf = pygame.Surface((WIDTH, HEIGHT))
    grid_surf.fill((100, 100, 100))

    grid = np.zeros(shape=(WIDTH, HEIGHT))

    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        inputs(grid)

        simulate(grid)

        render(screen, grid, grid_surf)

        debug(screen, font, clock)

        pygame.display.flip()

        clock.tick()

    pygame.quit()


if __name__ == "__main__":
    main()
