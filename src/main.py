import pygame as pg

from .constants import FPS, WIDTH, HEIGHT, AREA_CENTER, AREA_RADIUS
from .ball import Ball


pg.init()


class Game:
    def __init__(self):
        self.window = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        self.dt_fraction = 1.0

        self.balls = pg.sprite.Group()
        self.balls.add(
            Ball((WIDTH / 2, HEIGHT / 2), 16),
        )

        pg.display.set_caption('Bouncing Ball Physics')

    def update_sprites(self):
        self.balls.update(self.dt_fraction)
        self.balls.draw(self.window)

    def mainloop(self):
        self.window.fill((255, 255, 255))

        for e in pg.event.get():
            if e.type == pg.QUIT:
                self.running = False

        print(f'{self.clock.get_fps()} | {self.dt_fraction * 100:.2f}%')

        self.update_sprites()

        pg.display.update()
        self.dt_fraction = self.clock.tick(FPS) * FPS / 1000
