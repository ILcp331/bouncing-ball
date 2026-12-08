import math

import pygame as pg

from .ring import Ring
from ..utils.vector import PolarVector


class Ball(pg.sprite.Sprite):
    GRAVITY = 0.5

    def __init__(
        self,
        ring: Ring,
        pos: tuple[float, float],
        radius: float,
        color: tuple[int, int, int, int] = (255, 128, 128, 255),
        layer: int = 0,
        *groups
    ):
        self._layer = layer
        super().__init__(*groups)

        self.ring = ring
        self.radius = radius
        self.color = pg.Color(*color)

        self.pos = pg.Vector2(*pos)
        self.vel = pg.Vector2(0, 0)

        self.image = pg.Surface((self.radius * 2, self.radius * 2), pg.SRCALPHA)
        self.image.fill(pg.Color(255, 255, 255, 0))
        pg.draw.circle(  # Not using aacircle due to the clear cutoff on the edges
            self.image,
            self.color,
            (self.radius, self.radius),
            self.radius
        )
        self.rect = self.image.get_frect()
        self.rect.center = self.pos

        self.bounces = 0
        self.just_bounced = False

    def get_vector_from_center(self) -> PolarVector:
        dpos = self.pos - self.ring.pos
        vector = PolarVector.from_cartesian(dpos)

        return vector

    def is_outside_ring(self) -> bool:
        dx, dy = self.pos - self.ring.pos
        distance = math.sqrt(dx * dx + dy * dy) + self.radius
        area_radius = self.ring.radius - self.ring.thickness

        return distance > area_radius

    def snap_inbounds(self):
        offset_vector = PolarVector(
            self.ring.radius - self.ring.thickness - self.radius,
            self.get_vector_from_center().direction
        )

        self.pos = self.ring.pos + offset_vector.as_cartesian()

    def bounce(self):
        tangent_angle = self.get_vector_from_center().direction + 90

        vel_vector = PolarVector.from_cartesian(self.vel)
        vel_vector.reflect_direction(tangent_angle)

        self.vel = vel_vector.as_cartesian()

        # Don't count bouncing on comsecutive frames as multiple bounces (e.g. rolling on the ground)
        if not self.just_bounced:
            self.bounces += 1

    def physics(self, dt: float):
        self.vel.y += self.GRAVITY * dt

        self.pos += self.vel * dt

        if self.is_outside_ring():
            self.snap_inbounds()
            self.bounce()

            self.just_bounced = True

        else:
            self.just_bounced = False

    def update(self, dt: float):
        self.physics(dt)

        self.rect.center = self.pos
