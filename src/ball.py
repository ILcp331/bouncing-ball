import math

import pygame as pg

from .ring import Ring
from .vector import PolarVector


class Ball(pg.sprite.Sprite):
    GRAVITY = 1

    def __init__(
        self,
        ring: Ring,
        pos: tuple[float, float],
        radius: float,
        color: tuple[int, int, int] = (255, 128, 128),
        *groups
    ):
        super().__init__(*groups)
        self.ring = ring
        self.radius = radius
        self.color = pg.Color(*color)

        self.pos = pg.Vector2(*pos)
        self.vel = pg.Vector2(0, 0)
        self.center_vector = self.get_vector_from_center()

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

    def get_vector_from_center(self) -> PolarVector:
        dpos = self.pos - self.ring.pos
        vector = PolarVector.from_cartesian(dpos)

        return vector

    def is_outside_ring(self) -> bool:
        dx, dy = self.pos - self.ring.pos
        distance = math.sqrt(dx * dx + dy * dy) + self.radius
        area_radius = self.ring.radius - self.ring.thickness / 2

        return distance > area_radius

    def bounce(self):
        tangent_angle = self.center_vector.direction + 90

        vel_vector = PolarVector.from_cartesian(self.vel)
        vel_vector.reflect_direction(tangent_angle)

        self.vel = vel_vector.as_cartesian()

    def physics(self, dt: float):
        self.vel.y += self.GRAVITY * dt

        self.pos += self.vel * dt

        if self.is_outside_ring():
            self.bounce()

    def update(self, dt: float):
        self.physics(dt)

        self.center_vector = self.get_vector_from_center()
        self.rect.center = self.pos
