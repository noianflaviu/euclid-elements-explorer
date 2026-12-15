"""Unit tests for strict Euclidean construction parameter validation."""

import pytest

from src.maths_framework.geometry2d import Point2D
from src.services.models import ConstructionInputError
from src.services.validator import ConstructionValidator


def test_parse_float_and_delay_validation():
    assert ConstructionValidator.parse_float(" 2.5 ", "x") == 2.5
    assert ConstructionValidator.parse_float(-1, "x") == -1.0
    assert ConstructionValidator.validate_delay_ms(800) == 800

    for bad_f in (True, "  ", "abc", None, float("nan"), float("inf")):
        with pytest.raises(ConstructionInputError):
            ConstructionValidator.parse_float(bad_f, "x")

    for bad_d in (True, "500", 100, 6000):
        with pytest.raises(ConstructionInputError):
            ConstructionValidator.validate_delay_ms(bad_d)


def test_base_point_parsing_and_bounds():
    a, b = ConstructionValidator.parse_base_points("-1.5", "0", "1.5", "0.5")
    assert a == Point2D(-1.5, 0.0)
    assert b == Point2D(1.5, 0.5)

    with pytest.raises(ConstructionInputError):
        ConstructionValidator.validate_base_points("bad", Point2D(1, 0))
    with pytest.raises(ConstructionInputError):
        ConstructionValidator.validate_base_points(Point2D(6.0, 0.0), Point2D(1.0, 0.0))
    with pytest.raises(ConstructionInputError):
        ConstructionValidator.validate_base_points(Point2D(0.0, 0.0), Point2D(0.1, 0.0))
    with pytest.raises(ConstructionInputError):
        ConstructionValidator.validate_base_points(Point2D(-4.5, 0.0), Point2D(4.5, 0.0))
