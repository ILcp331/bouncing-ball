import pygame as pg

from .constants import FPS, TPS, WIDTH, HEIGHT
from .utils.vector import PolarVector
from .ui.text import draw_lines
from .sprites.ball import Ball
from .sprites.ring import Ring

pg.init()


class Game:
    RING_POS = (WIDTH / 2, HEIGHT / 2)
    RING_RADIUS = 450
    RING_THICKNESS = 16

    BALL_RADIUS = 16
    BALL_COUNT = 100
    BALL_OFFSET = (0.02, 0)
    BALL_INIT_POS = (
        RING_POS[0] - (BALL_COUNT / 2 * BALL_OFFSET[0]) + 3,
        RING_POS[1] - 325
    )
    BALL_COLOR_INIT_HSLA = (0, 100, 75, 100)
    BALL_COLOR_OFFSET_HSLA = (360 / BALL_COUNT, 0, 0, 0)

    DEBUG_RING_CENTER_RADIUS = 4
    DEBUG_LINE_THICKNESS = 4
    DEBUG_LINE_LENGTH = 64

    DEBUG_FONT = pg.font.SysFont('Consolas', 16)
    DEBUG_TEXT_COLOR = (128, 255, 128, 255)
    DEBUG_BG_COLOR = (0, 0, 0, 128)
    DEBUG_HIGHLIGHT_BORDER = 4
    DEBUG_HIGHLIGHT_PADDING = 12
    DEBUG_HIGHLIGHT_USE_RECT = False
    DEBUG_FOCUS_IDX_CHANGE = (1, 10, 100)

    def __init__(self):
        self.window = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True
        self.dt_fraction = 1.0

        self.debug_active = False
        self.debug_lines_left = []
        self.debug_lines_center = []
        self.debug_lines_right = []
        self.debug_focused_ball_idx = 0

        self.balls = pg.sprite.LayeredUpdates()

        # Sprites
        self.ring = Ring(self.RING_POS, self.RING_RADIUS, self.RING_THICKNESS)
        self.spawn_balls(
            self.BALL_COUNT,
            self.BALL_RADIUS,
            self.BALL_INIT_POS,
            self.BALL_OFFSET,
            self.BALL_COLOR_INIT_HSLA,
            self.BALL_COLOR_OFFSET_HSLA
        )

        pg.display.set_caption('Bouncing Ball Physics')

    def spawn_balls(
        self,
        ball_count: int,
        ball_radius: float,
        pos_init: tuple[float, float],
        pos_offset: tuple[float, float],
        color_init_hsla: tuple[int, int, int, int],
        color_offset_hsla: tuple[int, int, int, int],
    ):
        for n in range(ball_count):
            ball_pos = pos_init + pg.Vector2(*pos_offset) * n
            ball_color_hsla = (
                (color_init_hsla[0] + color_offset_hsla[0] * n) % 360,  # Hue
                (color_init_hsla[1] + color_offset_hsla[1] * n),        # Saturation
                (color_init_hsla[2] + color_offset_hsla[2] * n),        # Lightness
                (color_init_hsla[3] + color_offset_hsla[3] * n)         # Alpha
            )

            self.balls.add(
                Ball(
                    self.ring,
                    ball_pos,
                    ball_radius,
                    pg.Color.from_hsla(ball_color_hsla),
                    n,
                )
            )

    def update_sprites(self):
        self.ring.update()
        self.window.blit(self.ring.image, self.ring.rect)

        self.balls.update(self.dt_fraction)
        self.balls.draw(self.window)

    def update_debug(self):
        focused_ball = self.balls.get_sprite(self.debug_focused_ball_idx)

        # Renderers
        line_start = self.ring.pos
        line_end = self.ring.pos + focused_ball.get_vector_from_center().as_cartesian()

        pg.draw.aaline(
            self.window,
            focused_ball.color - pg.Color(64, 64, 64),
            line_start,
            line_end,
            width=self.DEBUG_LINE_THICKNESS
        )

        if self.DEBUG_HIGHLIGHT_USE_RECT:
            pg.draw.rect(
                self.window,
                (0, 0, 0, 255),
                (
                    focused_ball.rect.left - self.DEBUG_HIGHLIGHT_PADDING,
                    focused_ball.rect.top - self.DEBUG_HIGHLIGHT_PADDING,
                    2 * focused_ball.radius + 2 * self.DEBUG_HIGHLIGHT_PADDING,
                    2 * focused_ball.radius + 2 * self.DEBUG_HIGHLIGHT_PADDING,
                ),
                self.DEBUG_HIGHLIGHT_BORDER
            )
        else:
            pg.draw.circle(
                self.window,
                (0, 0, 0, 255),
                focused_ball.pos,
                focused_ball.radius + self.DEBUG_HIGHLIGHT_PADDING,
                self.DEBUG_HIGHLIGHT_BORDER
            )

        pg.draw.circle(
            self.window,
            self.ring.color,
            self.ring.pos,
            self.DEBUG_RING_CENTER_RADIUS,
        )

        # Text Overlays
        self.debug_lines_left = [
            f'Inspecting Ball #{self.debug_focused_ball_idx}:',
            f'no. of bounces: {focused_ball.bounces}',
            f'pos: {round(focused_ball.pos, 3)}',
            f'vel: {round(focused_ball.vel, 3)}',
            f'vel vector: {PolarVector.from_cartesian(focused_ball.vel):.3f}',
            f'pos vector: {focused_ball.get_vector_from_center():.3f}',
            f'is ball outside ring: {focused_ball.is_outside_ring()}'
        ]

        self.debug_lines_center = [
            f'FPS: {self.clock.get_fps():.2f} / {TPS} ({(self.dt_fraction * 100):.2f}%)',
            f'Total balls: {len(self.balls)}',
        ]

        self.debug_lines_right = [
            f'Ring pos: {self.ring.pos}',
        ]

        draw_lines(
            self.window,
            (8, 8),
            self.DEBUG_FONT,
            self.debug_lines_left,
            self.DEBUG_TEXT_COLOR,
            background=self.DEBUG_BG_COLOR,
            alignment='left'
        )

        draw_lines(
            self.window,
            (WIDTH / 2, 8),
            self.DEBUG_FONT,
            self.debug_lines_center,
            self.DEBUG_TEXT_COLOR,
            background=self.DEBUG_BG_COLOR,
            alignment='centered'
        )

        draw_lines(
            self.window,
            (WIDTH - 8, 8),
            self.DEBUG_FONT,
            self.debug_lines_right,
            self.DEBUG_TEXT_COLOR,
            background=self.DEBUG_BG_COLOR,
            alignment='right'
        )

    def mainloop(self):
        self.window.fill((255, 255, 255))

        for e in pg.event.get():
            if e.type == pg.QUIT:
                self.running = False

            if e.type == pg.KEYDOWN:
                if e.key == pg.K_0:
                    self.debug_active = not self.debug_active

                is_shift_held = not (e.mod & pg.KMOD_LSHIFT == 0)
                is_ctrl_held = not (e.mod & pg.KMOD_LCTRL == 0)

                change = self.DEBUG_FOCUS_IDX_CHANGE[is_shift_held + is_ctrl_held]

                if e.key == pg.K_LEFTBRACKET:
                    self.debug_focused_ball_idx -= change

                    if self.debug_focused_ball_idx < 0:
                        self.debug_focused_ball_idx += len(self.balls)

                if e.key == pg.K_RIGHTBRACKET:
                    self.debug_focused_ball_idx += change

                    if self.debug_focused_ball_idx >= len(self.balls):
                        self.debug_focused_ball_idx -= len(self.balls)

        self.update_sprites()

        if self.debug_active:
            self.update_debug()

        pg.display.update()
        self.dt_fraction = (self.clock.tick(FPS) / 1000) / (1 / TPS)
