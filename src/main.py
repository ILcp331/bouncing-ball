import pygame as pg

from .constants import FPS, TPS, WIDTH, HEIGHT
from .ball import Ball
from .ring import Ring

pg.init()


class Game:
    def __init__(self):
        self.window = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        self.dt_fraction = 1.0

        self.balls = pg.sprite.Group()

        # Sprites
        self.ring = Ring((WIDTH / 2, HEIGHT / 2), 450, 16)
        self.balls.add(
            Ball(self.ring, self.ring.pos + pg.Vector2(128, 0), 16),
        )

        pg.display.set_caption('Bouncing Ball Physics')

    def update_sprites(self):
        self.balls.update(self.dt_fraction)
        self.balls.draw(self.window)

        self.ring.update()
        self.window.blit(self.ring.image, self.ring.rect)

    def mainloop(self):
        self.window.fill((255, 255, 255))

        for e in pg.event.get():
            if e.type == pg.QUIT:
                self.running = False

        self.update_sprites()

        pg.display.update()
        self.dt_fraction = (self.clock.tick(FPS) / 1000) / (1 / TPS)
