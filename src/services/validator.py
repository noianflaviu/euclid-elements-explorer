"""Strict validation and safe parsing for Euclidean construction parameters."""

import math
from typing import Tuple

from src.maths_framework.geometry2d import Point2D
from src.services.models import ConstructionInputError

COORD_LIMIT = 5.0
MIN_BASE_DIST = 0.5
MAX_BASE_DIST = 8.0


class ConstructionValidator:
    """Validates base segment points, playback speeds, and raw GUI text inputs."""

    @staticmethod
    def parse_float(raw_value: object, name: str) -> float:
        """Safely parse a GUI string or number into a finite float."""
        if isinstance(raw_value, bool):
            raise ConstructionInputError(f"{name} must be a real number, not a boolean.")
        if isinstance(raw_value, (int, float)):
            val = float(raw_value)
        elif isinstance(raw_value, str):
            text = raw_value.strip()
            if not text:
                raise ConstructionInputError(f"{name} cannot be empty.")
            try:
                val = float(text)
            except ValueError as exc:
                raise ConstructionInputError(f"{name} must be a valid number.") from exc
        else:
            raise ConstructionInputError(f"{name} must be a valid number.")
        if not math.isfinite(val):
            raise ConstructionInputError(f"{name} must be finite.")
        return val

    @classmethod
    def validate_base_points(cls, a: object, b: object) -> Tuple[Point2D, Point2D]:
        """Validate two base points A and B within canvas bounds and non-degenerate spacing."""
        if not isinstance(a, Point2D) or not isinstance(b, Point2D):
            raise ConstructionInputError("Base points A and B must be Point2D instances.")
        for label, pt in (("A", a), ("B", b)):
            if abs(pt.x) > COORD_LIMIT or abs(pt.y) > COORD_LIMIT:
                raise ConstructionInputError(
                    f"Point {label} coordinates must lie within [-{COORD_LIMIT}, {COORD_LIMIT}]."
                )
        dist = a.distance_to(b)
        if not (MIN_BASE_DIST <= dist <= MAX_BASE_DIST):
            raise ConstructionInputError(
                f"Distance |AB| must be between {MIN_BASE_DIST} and {MAX_BASE_DIST} units."
            )
        return a, b

    @classmethod
    def parse_base_points(
        cls, ax: object, ay: object, bx: object, by: object
    ) -> Tuple[Point2D, Point2D]:
        """Parse four raw GUI coordinate values into validated base points (A, B)."""
        p_a = Point2D(cls.parse_float(ax, "A.x"), cls.parse_float(ay, "A.y"))
        p_b = Point2D(cls.parse_float(bx, "B.x"), cls.parse_float(by, "B.y"))
        return cls.validate_base_points(p_a, p_b)

    @staticmethod
    def validate_delay_ms(delay_ms: object) -> int:
        """Validate the step animation interval in milliseconds (150..5000 ms)."""
        if isinstance(delay_ms, bool) or not isinstance(delay_ms, int):
            raise ConstructionInputError("Animation delay must be an integer in milliseconds.")
        if not (150 <= delay_ms <= 5000):
            raise ConstructionInputError("Animation delay must be between 150 and 5000 ms.")
        return delay_ms
