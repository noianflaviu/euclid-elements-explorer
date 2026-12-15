"""Unit tests for EuclidExplorerService Master/Detail state and playback."""

import pytest

from src.maths_framework.geometry2d import Point2D
from src.services.explorer_service import EuclidExplorerService
from src.services.models import ConstructionInputError


def test_selection_navigation_and_updates():
    svc = EuclidExplorerService()
    assert svc.selected_id == "I.1"
    assert svc.base_points == (Point2D(-1.5, -0.5), Point2D(1.5, -0.5))
    assert svc.step_index == 0
    assert svc.total_steps() == 4
    assert svc.is_at_last_step() is False

    # Prev clamped at 0
    assert svc.prev_step().step_number == 1
    assert svc.next_step().step_number == 2
    assert svc.set_step(3).step_number == 4
    assert svc.is_at_last_step() is True
    # Next clamped at last step
    assert svc.next_step().step_number == 4
    assert svc.prev_step().step_number == 3
    assert svc.reset_steps().step_number == 1

    # Update base points rebuilds coordinates while keeping proof selected
    detail = svc.update_base_points(Point2D(-2.0, 0.0), Point2D(2.0, 0.0))
    assert detail.node.node_id == "I.1"
    assert svc.base_points == (Point2D(-2.0, 0.0), Point2D(2.0, 0.0))

    # Select deeper proof (I.46) and inspect dependency hierarchy
    sq = svc.select_proof("I.46")
    assert "I.11" in sq.prerequisites
    assert "P1" in sq.ancestors
    assert svc.graph.get_node("I.46").category == "proposition"

    with pytest.raises(ConstructionInputError):
        svc.select_proof("   ")
    with pytest.raises(ConstructionInputError):
        svc.select_proof("UNKNOWN")
    with pytest.raises(ConstructionInputError):
        svc.set_step(True)
    with pytest.raises(ConstructionInputError):
        svc.set_step(99)


def test_levels_search_and_report_export():
    svc = EuclidExplorerService()
    levels = svc.topological_levels()
    assert len(levels) >= 5
    assert [n.node_id for n in levels[0]] == ["CN1", "P1", "P2", "P3"]

    postulates = svc.search_nodes(category="postulate")
    assert len(postulates) == 3
    squares = svc.search_nodes(query="square", category="proposition")
    assert [n.node_id for n in squares] == ["I.46"]

    report = svc.export_proof_report()
    assert "Prop I.1: Equilateral Triangle" in report
    assert "Construction Steps:" in report

    with pytest.raises(ConstructionInputError):
        svc.search_nodes(query=123)  # type: ignore[arg-type]
    with pytest.raises(ConstructionInputError):
        svc.search_nodes(category="invalid")
