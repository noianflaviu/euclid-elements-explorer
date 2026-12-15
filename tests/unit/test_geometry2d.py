"""Unit tests for the custom 2D Euclidean geometry framework."""

import math
import pytest

from src.maths_framework.exceptions import (
    DegenerateConstructionError,
    InvalidGeometryError,
)
from src.maths_framework.geometry2d import Circle2D, Line2D, Point2D


def test_point2d_operations_and_validation():
    a = Point2D(0, 0)
    b = Point2D(3, 4)
    assert (a.x, a.y) == (0.0, 0.0)
    assert math.isclose(a.distance_to(b), 5.0)
    assert a.midpoint(b) == Point2D(1.5, 2.0)
    assert a.translate(2, -1) == Point2D(2.0, -1.0)
    assert (a == "not a point") is False
    assert repr(a) == "Point2D(x=0.0, y=0.0)"

    with pytest.raises(InvalidGeometryError):
        Point2D(True, 0)
    with pytest.raises(InvalidGeometryError):
        Point2D(float("nan"), 0)
    with pytest.raises(InvalidGeometryError):
        a.distance_to("bad")  # type: ignore[arg-type]
    with pytest.raises(InvalidGeometryError):
        a.is_close(b, tol=0.0)


def test_line2d_contains_and_intersections():
    l1 = Line2D(Point2D(0, 0), Point2D(2, 2))
    l2 = Line2D(Point2D(0, 2), Point2D(2, 0))
    parallel = Line2D(Point2D(0, 1), Point2D(2, 3))

    assert l1.p1 == Point2D(0, 0)
    assert l1.p2 == Point2D(2, 2)
    assert l1.contains(Point2D(1, 1)) is True
    assert l1.contains(Point2D(1, 2)) is False
    assert l1.intersect_line(l2) == Point2D(1.0, 1.0)
    assert l1.intersect_line(parallel) is None

    with pytest.raises(InvalidGeometryError):
        Line2D("a", Point2D(1, 1))  # type: ignore[arg-type]
    with pytest.raises(DegenerateConstructionError):
        Line2D(Point2D(1, 1), Point2D(1, 1))
    with pytest.raises(InvalidGeometryError):
        l1.contains("bad")  # type: ignore[arg-type]
    with pytest.raises(InvalidGeometryError):
        l1.intersect_line("bad")  # type: ignore[arg-type]


def test_circle2d_construction_and_circle_intersections():
    c1 = Circle2D(Point2D(0, 0), 2.0)
    c2 = Circle2D.from_center_and_point(Point2D(2, 0), Point2D(0, 0))
    assert c1.center == Point2D(0, 0)
    assert c1.radius == 2.0
    assert c1.contains_on_boundary(Point2D(0, 2)) is True
    assert c1.contains_on_boundary(Point2D(0, 1)) is False

    # Euclid I.1 equilateral triangle vertices from intersecting circles
    pts = c1.intersect_circle(c2)
    assert len(pts) == 2
    assert math.isclose(pts[0].x, 1.0) and math.isclose(abs(pts[0].y), math.sqrt(3.0))

    # Tangent circles -> 1 point; disjoint circles -> 0 points
    tangent = Circle2D(Point2D(4, 0), 2.0)
    assert c1.intersect_circle(tangent) == [Point2D(2.0, 0.0)]
    far = Circle2D(Point2D(10, 0), 1.0)
    assert c1.intersect_circle(far) == []

    with pytest.raises(DegenerateConstructionError):
        c1.intersect_circle(Circle2D(Point2D(0, 0), 3.0))
    with pytest.raises(InvalidGeometryError):
        Circle2D("bad", 1.0)  # type: ignore[arg-type]
    with pytest.raises(InvalidGeometryError):
        Circle2D(Point2D(0, 0), 0.0)
    with pytest.raises(InvalidGeometryError):
        Circle2D.from_center_and_point("bad", Point2D(1, 0))  # type: ignore[arg-type]
    with pytest.raises(DegenerateConstructionError):
        Circle2D.from_center_and_point(Point2D(1, 1), Point2D(1, 1))
    with pytest.raises(InvalidGeometryError):
        c1.contains_on_boundary("bad")  # type: ignore[arg-type]
    with pytest.raises(InvalidGeometryError):
        c1.intersect_circle("bad")  # type: ignore[arg-type]


def test_circle_line_intersections():
    c = Circle2D(Point2D(0, 0), 2.0)

    secant = Line2D(Point2D(-5, 0), Point2D(5, 0))
    pts = c.intersect_line(secant)
    assert pts == [Point2D(-2.0, 0.0), Point2D(2.0, 0.0)]

    tangent = Line2D(Point2D(-5, 2), Point2D(5, 2))
    assert c.intersect_line(tangent) == [Point2D(0.0, 2.0)]

    miss = Line2D(Point2D(-5, 5), Point2D(5, 5))
    assert c.intersect_line(miss) == []

    with pytest.raises(InvalidGeometryError):
        c.intersect_line("bad")  # type: ignore[arg-type]