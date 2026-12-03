import pygame as pg

from .constants import FPS, TPS, WIDTH, HEIGHT
from .vector import PolarVector
from .ball import Ball
from .ring import Ring

pg.init()


class Game:
    DEBUG_RING_CENTER_RADIUS = 4
    DEBUG_LINE_THICKNESS = 4
    DEBUG_LINE_LENGTH = 64

    def __init__(self):
        self.window = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        self.debug_active = True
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

    def draw_debug(self):
        for ball in self.balls:
            line_vector = PolarVector(self.DEBUG_LINE_LENGTH, ball.angle)

            line_start = self.ring.pos.copy()
            line_end = line_vector.as_cartesian() + line_start

            pg.draw.line(
                self.window,
                ball.color,
                line_start,
                line_end,
                width=self.DEBUG_LINE_THICKNESS
            )

        pg.draw.circle(
            self.window,
            self.ring.color,
            self.ring.pos,
            self.DEBUG_RING_CENTER_RADIUS,
        )

    def mainloop(self):
        self.window.fill((255, 255, 255))

        for e in pg.event.get():
            if e.type == pg.QUIT:
                self.running = False

            if e.type == pg.KEYDOWN:
                if e.key == pg.K_0:
                    self.debug_active = not self.debug_active

        self.update_sprites()

        if self.debug_active:
            self.draw_debug()

        pg.display.update()
        self.dt_fraction = (self.clock.tick(FPS) / 1000) / (1 / TPS)
