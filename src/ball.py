import pygame as pg

from .ring import Ring


class Ball(pg.sprite.Sprite):
    GRAVITY = 1

    def __init__(
        self,
        pos: tuple[float, float],
        radius: float,
        color: tuple[int, int, int] = (255, 128, 128),
        *groups
    ):
        super().__init__(*groups)
        self.radius = radius
        self.color = pg.Color(*color)

        self.pos = pg.Vector2(*pos)
        self.vel = pg.Vector2(0, 0)

        self.image = pg.Surface((self.radius * 2, self.radius * 2), pg.SRCALPHA)
        self.image.fill(pg.Color(255, 255, 255, 0))
        pg.draw.circle(
            self.image,
            self.color,
            (self.radius, self.radius),
            self.radius
        )
        self.rect = self.image.get_rect()
        self.rect.center = self.pos

    def physics(self, dt: float):
        self.vel.y += self.GRAVITY * dt

        self.pos += self.vel * dt

    def update(self, dt: float):
        self.physics(dt)

        self.rect.center = self.pos

        print(self.rect)
