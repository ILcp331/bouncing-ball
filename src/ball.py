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
        self.angle = self.calc_angle_to_ring()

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

    def calc_angle_to_ring(self) -> float:
        dx, dy = self.pos - self.ring.pos

        theta = math.atan2(dy, dx)
        theta = math.degrees(theta)

        return theta

    def is_outside_ring(self) -> bool:
        dx, dy = self.pos - self.ring.pos
        distance = math.sqrt(dx * dx + dy * dy) + self.radius
        area_radius = self.ring.radius - self.ring.thickness / 2

        return distance > area_radius

    def bounce(self):
        tangent_angle = self.angle + 90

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

        self.angle = self.calc_angle_to_ring()
        self.rect.center = self.pos
