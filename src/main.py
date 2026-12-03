import pygame as pg

from .constants import FPS, TPS, WIDTH, HEIGHT
from .vector import PolarVector
from .ball import Ball
from .ring import Ring

pg.init()


class Game:
    BALL_SPAWN_OFFSET = (0, -256)

    DEBUG_RING_CENTER_RADIUS = 4
    DEBUG_LINE_THICKNESS = 4
    DEBUG_LINE_LENGTH = 64

    def __init__(self):
        self.window = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        self.debug_active = False
        self.dt_fraction = 1.0

        self.balls = pg.sprite.Group()

        # Sprites
        self.ring = Ring((WIDTH / 2, HEIGHT / 2), 450, 16)
        self.spawn_balls(
            64,
            16,
            self.ring.pos + self.BALL_SPAWN_OFFSET,
            (0.0001, 0),
            (0, 100, 75, 100),
            (8, 0, 0, 0)
        )

        pg.display.set_caption('Bouncing Ball Physics')

    def spawn_balls(
        self,
        ball_count: int,
        ball_radius: float,
        init_pos: tuple[float, float],
        pos_offset: tuple[float, float],
        init_color_hsla: tuple[int, int, int, int],
        color_offset_hsla: tuple[int, int, int, int],
    ):
        for n in range(ball_count):
            ball_pos = init_pos + pg.Vector2(*pos_offset) * n
            ball_color_hsla = (
                (init_color_hsla[0] + color_offset_hsla[0] * n) % 360,  # Hue
                (init_color_hsla[1] + color_offset_hsla[1] * n),        # Saturation
                (init_color_hsla[2] + color_offset_hsla[2] * n),        # Lightness
                (init_color_hsla[3] + color_offset_hsla[3] * n)         # Alpha
            )

            self.balls.add(
                Ball(
                    self.ring,
                    ball_pos,
                    ball_radius,
                    pg.Color.from_hsla(ball_color_hsla),
                )
            )

    def update_sprites(self):
        self.ring.update()
        self.window.blit(self.ring.image, self.ring.rect)

        self.balls.update(self.dt_fraction)
        self.balls.draw(self.window)

    def draw_debug(self):
        for ball in self.balls:
            line_start = self.ring.pos
            line_end = self.ring.pos + ball.get_vector_from_center().as_cartesian()

            pg.draw.aaline(
                self.window,
                ball.color - pg.Color(64, 64, 64),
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
