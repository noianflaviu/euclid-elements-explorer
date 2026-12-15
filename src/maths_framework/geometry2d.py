"""Custom 2D Euclidean geometry framework (points, lines, circles, intersections)."""

import math
from typing import List, Optional, Union

from src.maths_framework.exceptions import (
    DegenerateConstructionError,
    InvalidGeometryError,
)

RealLike = Union[int, float]
EPSILON = 1e-9


def _validate_real(value: object, name: str) -> float:
    """Validate that a value is a finite real number (excluding booleans)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidGeometryError(f"{name} must be a real number (int or float).")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise InvalidGeometryError(f"{name} must be finite (not NaN or infinity).")
    return numeric


def _validate_positive_tol(tol: object) -> float:
    """Validate that a tolerance parameter is a strictly positive finite float."""
    numeric = _validate_real(tol, "tol")
    if numeric <= 0.0:
        raise InvalidGeometryError("tol must be strictly positive.")
    return numeric


class Point2D:
    """Immutable 2D Euclidean point (x, y) built from scratch."""

    def __init__(self, x: RealLike, y: RealLike) -> None:
        """Initialize a 2D point from validated finite real coordinates."""
        self._x = _validate_real(x, "x")
        self._y = _validate_real(y, "y")

    @property
    def x(self) -> float:
        """Return the x coordinate."""
        return self._x

    @property
    def y(self) -> float:
        """Return the y coordinate."""
        return self._y

    @staticmethod
    def _ensure_point(other: object) -> "Point2D":
        """Verify that an operand is a Point2D instance."""
        if not isinstance(other, Point2D):
            raise InvalidGeometryError("Operand must be a Point2D instance.")
        return other

    def distance_to(self, other: "Point2D") -> float:
        """Compute the Euclidean distance to another Point2D."""
        target = self._ensure_point(other)
        return math.hypot(self._x - target._x, self._y - target._y)

    def midpoint(self, other: "Point2D") -> "Point2D":
        """Compute the midpoint between this point and another Point2D."""
        target = self._ensure_point(other)
        return Point2D((self._x + target._x) / 2.0, (self._y + target._y) / 2.0)

    def translate(self, dx: RealLike, dy: RealLike) -> "Point2D":
        """Return a new point shifted by (dx, dy)."""
        shift_x = _validate_real(dx, "dx")
        shift_y = _validate_real(dy, "dy")
        return Point2D(self._x + shift_x, self._y + shift_y)

    def is_close(self, other: "Point2D", tol: RealLike = EPSILON) -> bool:
        """Return True if another point matches within the positive tolerance."""
        target = self._ensure_point(other)
        valid_tol = _validate_positive_tol(tol)
        return math.isclose(
            self._x, target._x, rel_tol=valid_tol, abs_tol=valid_tol
        ) and math.isclose(
            self._y, target._y, rel_tol=valid_tol, abs_tol=valid_tol
        )

    def __eq__(self, other: object) -> bool:
        """Compare two Point2D instances for approximate equality."""
        if not isinstance(other, Point2D):
            return False
        return self.is_close(other)

    def __repr__(self) -> str:
        """Return an unambiguous developer representation."""
        return f"Point2D(x={self._x}, y={self._y})"


class Line2D:
    """Immutable infinite 2D Euclidean line defined by two distinct points."""

    def __init__(self, p1: Point2D, p2: Point2D) -> None:
        """Initialize a line through two distinct validated Point2D instances."""
        if not isinstance(p1, Point2D) or not isinstance(p2, Point2D):
            raise InvalidGeometryError("Line2D requires two Point2D instances.")
        if p1.distance_to(p2) < EPSILON:
            raise DegenerateConstructionError("Cannot define a line from two identical points.")
        self._p1 = p1
        self._p2 = p2
        self._a = p1.y - p2.y
        self._b = p2.x - p1.x
        self._c = p1.x * p2.y - p2.x * p1.y

    @property
    def p1(self) -> Point2D:
        """Return the first defining point."""
        return self._p1

    @property
    def p2(self) -> Point2D:
        """Return the second defining point."""
        return self._p2

    def contains(self, point: Point2D, tol: RealLike = 1e-7) -> bool:
        """Return True if a point lies on the line within perpendicular distance tol."""
        if not isinstance(point, Point2D):
            raise InvalidGeometryError("point must be a Point2D instance.")
        valid_tol = _validate_positive_tol(tol)
        dist = abs(self._a * point.x + self._b * point.y + self._c) / math.hypot(
            self._a, self._b
        )
        return dist <= valid_tol

    def intersect_line(self, other: "Line2D") -> Optional[Point2D]:
        """Compute the intersection point with another line, or None if parallel."""
        if not isinstance(other, Line2D):
            raise InvalidGeometryError("other must be a Line2D instance.")
        det = self._a * other._b - other._a * self._b
        if abs(det) < EPSILON:
            return None
        x = (self._b * other._c - other._b * self._c) / det
        y = (other._a * self._c - self._a * other._c) / det
        return Point2D(x, y)


class Circle2D:
    """Immutable 2D Euclidean circle defined by a center point and positive radius."""

    def __init__(self, center: Point2D, radius: RealLike) -> None:
        """Initialize a circle from a Point2D center and strictly positive radius."""
        if not isinstance(center, Point2D):
            raise InvalidGeometryError("center must be a Point2D instance.")
        r = _validate_real(radius, "radius")
        if r <= EPSILON:
            raise InvalidGeometryError("radius must be strictly positive.")
        self._center = center
        self._radius = r

    @classmethod
    def from_center_and_point(cls, center: Point2D, edge_point: Point2D) -> "Circle2D":
        """Construct a circle centered at center passing through edge_point (Postulate 3)."""
        if not isinstance(center, Point2D) or not isinstance(edge_point, Point2D):
            raise InvalidGeometryError("center and edge_point must be Point2D instances.")
        radius = center.distance_to(edge_point)
        if radius < EPSILON:
            raise DegenerateConstructionError("Center and boundary point cannot coincide.")
        return cls(center, radius)

    @property
    def center(self) -> Point2D:
        """Return the center point of the circle."""
        return self._center

    @property
    def radius(self) -> float:
        """Return the radius of the circle."""
        return self._radius

    def contains_on_boundary(self, point: Point2D, tol: RealLike = 1e-7) -> bool:
        """Return True if point lies on the circle circumference within tol."""
        if not isinstance(point, Point2D):
            raise InvalidGeometryError("point must be a Point2D instance.")
        valid_tol = _validate_positive_tol(tol)
        return abs(self._center.distance_to(point) - self._radius) <= valid_tol

    def intersect_circle(self, other: "Circle2D") -> List[Point2D]:
        """Compute all intersection points (0, 1, or 2) with another non-concentric circle."""
        if not isinstance(other, Circle2D):
            raise InvalidGeometryError("other must be a Circle2D instance.")
        d = self._center.distance_to(other._center)
        if d < EPSILON:
            raise DegenerateConstructionError(
                "Concentric circles do not have isolated intersection points."
            )
        if d > self._radius + other._radius + EPSILON or d < abs(self._radius - other._radius) - EPSILON:
            return []

        a = (self._radius * self._radius - other._radius * other._radius + d * d) / (2.0 * d)
        h_sq = self._radius * self._radius - a * a
        h = 0.0 if h_sq < EPSILON else math.sqrt(h_sq)

        ux = (other._center.x - self._center.x) / d
        uy = (other._center.y - self._center.y) / d
        mx = self._center.x + a * ux
        my = self._center.y + a * uy

        if h == 0.0:
            return [Point2D(mx, my)]
        return [
            Point2D(mx - h * uy, my + h * ux),
            Point2D(mx + h * uy, my - h * ux),
        ]

    def intersect_line(self, line: Line2D) -> List[Point2D]:
        """Compute all intersection points (0, 1, or 2) between this circle and a line."""
        if not isinstance(line, Line2D):
            raise InvalidGeometryError("line must be a Line2D instance.")
        dx = line.p2.x - line.p1.x
        dy = line.p2.y - line.p1.y
        fx = line.p1.x - self._center.x
        fy = line.p1.y - self._center.y

        qa = dx * dx + dy * dy
        qb = 2.0 * (fx * dx + fy * dy)
        qc = fx * fx + fy * fy - self._radius * self._radius
        disc = qb * qb - 4.0 * qa * qc

        if disc < -EPSILON:
            return []
        if disc <= EPSILON:
            t = -qb / (2.0 * qa)
            return [Point2D(line.p1.x + t * dx, line.p1.y + t * dy)]

        sqrt_disc = math.sqrt(disc)
        t1 = (-qb - sqrt_disc) / (2.0 * qa)
        t2 = (-qb + sqrt_disc) / (2.0 * qa)
        return [
            Point2D(line.p1.x + t1 * dx, line.p1.y + t1 * dy),
            Point2D(line.p1.x + t2 * dx, line.p1.y + t2 * dy),
        ]