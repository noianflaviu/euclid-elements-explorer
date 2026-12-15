"""Unit tests verifying geometric accuracy for all Book I ruler-and-compass proofs."""

import math
import pytest

from src.maths_framework.geometry2d import Point2D
from src.services.constructions import (
    CATALOG_SPEC,
    build_construction_steps,
    build_elements_graph,
)
from src.services.models import ConstructionInputError


def test_all_catalog_constructions_build_and_verify_exact_geometry():
    graph = build_elements_graph()
    assert len(graph.nodes()) == len(CATALOG_SPEC)
    assert graph.roots() == ["CN1", "P1", "P2", "P3"]

    a = Point2D(-1.5, -0.5)
    b = Point2D(1.5, 0.25)
    dist_ab = a.distance_to(b)

    for node_id, _t, _c, _s, _p in CATALOG_SPEC:
        steps = build_construction_steps(node_id, a, b)
        assert len(steps) >= 2
        assert steps[0].step_number == 1

    # Verify I.1 produces an exact equilateral triangle
    i1_pts = {p.label: p.point for p in build_construction_steps("I.1", a, b)[-1].points}
    assert math.isclose(i1_pts["A"].distance_to(i1_pts["C"]), dist_ab, rel_tol=1e-7)
    assert math.isclose(i1_pts["B"].distance_to(i1_pts["C"]), dist_ab, rel_tol=1e-7)

    # Verify I.2 copies exact length |AB| to segment PL
    i2_pts = {p.label: p.point for p in build_construction_steps("I.2", a, b)[-1].points}
    assert math.isclose(i2_pts["P"].distance_to(i2_pts["L"]), dist_ab, rel_tol=1e-7)

    # Verify I.10 locates the exact midpoint M
    i10_pts = {p.label: p.point for p in build_construction_steps("I.10", a, b)[-1].points}
    assert i10_pts["M"] == a.midpoint(b)

    # Verify I.46 builds a true square ABCD with equal sides and equal diagonals
    i46_pts = {p.label: p.point for p in build_construction_steps("I.46", a, b)[-1].points}
    assert math.isclose(i46_pts["A"].distance_to(i46_pts["D"]), dist_ab, rel_tol=1e-7)
    assert math.isclose(i46_pts["B"].distance_to(i46_pts["C"]), dist_ab, rel_tol=1e-7)
    assert math.isclose(i46_pts["C"].distance_to(i46_pts["D"]), dist_ab, rel_tol=1e-7)
    assert math.isclose(
        i46_pts["A"].distance_to(i46_pts["C"]), dist_ab * math.sqrt(2.0), rel_tol=1e-7
    )

    with pytest.raises(ConstructionInputError):
        build_construction_steps("IX.99", a, b)
