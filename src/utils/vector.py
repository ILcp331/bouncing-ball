import math

import pygame as pg

pg.init()


_RectVector = tuple[float, float] | pg.Vector2


class PolarVector:
    RANGE_0_360 = False
    """Whether to wrap the direction of this vector to be between 0° and 360°. If False, direction \
    is wrapped to -180° and 180° instead."""

    def __init__(
        self,
        magnitude: float,
        direction: float,
    ):
        """Initializes a polar vector object using given magitube and direction components.

        Args:
            magnitude (float): The magnitude of the vector.
            direction (float): The direction of the vector. Measured in degrees
        """
        self.magnitude = magnitude
        self.direction = direction
        self.normalize_direction()

    @classmethod
    def from_cartesian(cls, cartesian: _RectVector) -> PolarVector:
        """Initializes a new PolarVector by converting a given rectangular vector.

        Args:
            cartesian (RectVector): Cartesian coordinates to be used for conversion.

        Returns:
            PolarVector: The resulting converted vector in polar form.
        """

        polar = pg.Vector2(*cartesian).as_polar()

        return cls(*polar)

    def __str__(self):
        return f'({self.magnitude}, {self.direction}°)'

    def __repr__(self):
        return f'PolarVector({self.magnitude}, {self.direction})'

    def __format__(self, format_spec):
        if format_spec == 'deg':
            return f'({self.magnitude}, {self.direction}°)'

        if format_spec == 'rad':
            return f'({self.magnitude}, {math.radians(self.direction)})'

        magnitude_formatted = self.magnitude.__format__(format_spec)
        direction_formatted = self.direction.__format__(format_spec)
        return f'({magnitude_formatted}, {direction_formatted}°)'

    # ADDITION
    def __add__(self, other):
        other = PolarVector._validify_vector(other)
        if other == NotImplemented:
            return NotImplemented

        self_cart = self.as_cartesian()
        other_cart = other.as_cartesian()

        result_cart = self_cart + other_cart
        result_polar = PolarVector.from_cartesian(result_cart)

        return result_polar

    def __radd__(self, other):
        return self.__add__(other)

    # NEGATION
    def __neg__(self):
        new_dir = self.direction + 180

        result = PolarVector(self.magnitude, new_dir)
        result.normalize_direction()

        return result

    # SUBTRACTION
    def __sub__(self, other):
        other = PolarVector._validify_vector(other)
        if other == NotImplemented:
            return NotImplemented

        return self.__add__(other.__neg__())

    def __rsub__(self, other):
        other = PolarVector._validify_vector(other)
        if other == NotImplemented:
            return NotImplemented

        return other.__add__(self.__neg__())

    # MULTIPLICATION
    def __mul__(self, other):
        # The scalar has to be a number
        if not isinstance(other, (int, float)):
            return NotImplemented

        result = PolarVector(self.magnitude * other, self.direction)

        # Magnitude would be negative if the scalar was negative
        if result.magnitude < 0:
            result.magnitude = abs(result.magnitude)

            result.direction += 180  # Flip direction in this case
            result.normalize_direction()

        return result

    def __rmul__(self, other):
        return self.__mul__(other)

    # COMPARISON
    def __eq__(self, value):
        value = PolarVector._validify_vector(value)
        if value == NotImplemented:
            return NotImplemented

        # Other value is invalid
        if value == NotImplemented:
            return False

        if not math.isclose(self.magnitude, value.magnitude):
            return False

        if not math.isclose(self.direction, value.direction):
            return False

        return True

    # OTHER DUNDERS
    def __iter__(self):
        yield self.magnitude
        yield self.direction

    def __round__(self, ndigits=None):
        return PolarVector(
            round(self.magnitude, ndigits),
            round(self.direction, ndigits)
        )

    # UTILITY METHODS
    def normalize_direction(self) -> None:
        """Normalizes this vector's direction in place to be between -180° and 180° (0° and 360° if \
           `PolarVector.RANGE_0_360` is True).

        Essentially does the same thing as `self.direction = PolarVector.normalize_angle(self.direction)`.
        """

        self.direction = PolarVector.find_normalized_angle(self.direction)

    def reflect_direction(self, mirror_angle: float) -> None:
        """Reflects this vector's direction in place off of a "mirror" based on its angle.

        Args:
            mirror_angle (float): The angle of the mirror line that this vector will be reflected off of.

        Raises:
            TypeError: If a non-number (neither int or float) is passed into `mirror_angle`.
        """

        if not isinstance(mirror_angle, (int, float)):
            raise TypeError(
                f'Mirror angle must be a number, '
                f'got {mirror_angle} of type {type(mirror_angle)} instead.'
            )

        self.direction = 2 * mirror_angle - self.direction
        self.normalize_direction()

    def dot_with(self, other: PolarVector) -> float:
        """Calculates the dot product between this PolarVector and another.

        `v1.dot_with(v2)` is the same as `PolarVector.dot(v1, v2)`.

        Args:
            other (PolarVector): The other vector.

        Returns:
            float: The resulting scalar value.
        """

        return PolarVector.dot(self, other)

    @staticmethod
    def dot(a: PolarVector, b: PolarVector) -> float:
        """Calculates the dot product between two PolarVectors.

        Args:
            a (PolarVector): Vector A
            b (PolarVector): Vector B

        Returns:
            float: The resulting scalar value.
        """

        v1 = PolarVector._validify_vector(a)
        v2 = PolarVector._validify_vector(b)

        if v1 == NotImplemented:
            raise TypeError(
                f'Vector A must be a polar vector of a tuple consisting of 2 numbers, '
                f'got {a} instead.'
            )

        if v2 == NotImplemented:
            raise TypeError(
                f'Vector B must be a polar vector of a tuple consisting of 2 numbers, '
                f'got {b} instead.'
            )

        r1 = v1.magnitude
        r2 = v2.magnitude
        theta1 = math.radians(v1.direction)
        theta2 = math.radians(v2.direction)

        return r1 * r2 * math.cos(theta2 - theta1)

    def as_cartesian(self) -> pg.Vector2:
        """Converts this vector into cartesian coordinates.

        Returns:
            pg.Vector2: The converted rectangular vector.
        """

        cart = pg.Vector2()
        cart.from_polar((self.magnitude, self.direction))

        return cart

    def copy(self) -> PolarVector:
        """Returns a copy of this polar vector with identical components.

        Returns:
            PolarVector: A duplicated version of this vector.
        """
        return PolarVector(self.magnitude, self.direction)

    @staticmethod
    def find_normalized_angle(angle: float) -> float:
        """Normalizes an angle to be between -180° and 180° (0° and 360° if `PolarVector.RANGE_0_360` \
           is True).

        Args:
            angle (float): The angle to normalize.

        Returns:
            float: The normalized version of the input angle.
        """

        if PolarVector.RANGE_0_360:
            return angle % 360

        return (angle + 180) % 360 - 180

    @staticmethod
    def _validify_vector(other) -> PolarVector:
        # Other is simply another vector, don't need to do anything
        if isinstance(other, PolarVector):
            return other

        # Other is not a tuple (invalid)
        if not isinstance(other, tuple):
            return NotImplemented

        # Other is a tuple that doesn't have exactly 2 elements (invalid)
        if len(other) != 2:
            raise ValueError(
                f'Operand vector tuple must have exactly 2 items: (r, θ), '
                f'got {other} with {len(other)} items instead.'
            )

        # Other is a tuple but doesn't consist of numbers (invalid)
        if not (isinstance(other[0], (int, float)) and
                isinstance(other[1], (int, float))):
            raise TypeError(
                f'Operand vector tuple must be composed of exact 2 numbers, '
                f'got {other} with items of type {type(other[0])} and {type(other[1])} instead.'
            )

        # Other is a tuple consisting of exactly 2 numbers
        return PolarVector(*other)


__all__ = [
    'PolarVector'
]


if __name__ == "__main__":
    print('===== Vector Arithmetics =====')
    v1 = PolarVector(2, 30)
    v2 = PolarVector(3, 60)
    print(f'{v1} + {v2} = {v1 + v2}')
    print(f'{v1} - {v2} = {v1 - v2}')
    print(f'{v1} * 2 = {v1 * 2}')
    print(f'{v2} * 1/3 = {v2 * (1/3)}')
    print()

    print('===== Vector Dot Product =====')
    c1 = v1.as_cartesian()
    c2 = v2.as_cartesian()

    dotv = PolarVector.dot(v1, v2)
    dotc = pg.Vector2.dot(c1, c2)

    print(f'{v1} • {v2} = {dotv}')
    print()
