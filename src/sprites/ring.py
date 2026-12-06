import pygame as pg


class Ring(pg.sprite.Sprite):
    def __init__(
        self,
        pos: tuple[float, float],
        radius: float,
        thickness: float,
        color: tuple[int, int, int] = (0, 0, 0),
        *groups
    ):
        super().__init__(*groups)
        self.radius = radius
        self.thickness = thickness
        self.color = pg.Color(*color)

        self.pos = pg.Vector2(*pos)
        self.vel = pg.Vector2(0, 0)

        self.image = pg.Surface(
            (self.radius * 2 + self.thickness,
             self.radius * 2 + self.thickness),
            pg.SRCALPHA
        )
        self.image.fill(pg.Color(255, 255, 255, 0))
        pg.draw.aacircle(
            self.image,
            self.color,
            (self.radius + self.thickness / 2,
             self.radius + self.thickness / 2),
            self.radius,
            self.thickness,
        )
        self.rect = self.image.get_frect()
        self.rect.center = self.pos

    def update(self):
        pass
