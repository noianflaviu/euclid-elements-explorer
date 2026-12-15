"""Unit tests for the custom Euclid's Elements DependencyGraph."""

import pytest

from src.maths_framework.dependency_graph import DependencyGraph, ProofNode
from src.maths_framework.exceptions import DependencyGraphError


def test_proof_node_validation_and_properties():
    node = ProofNode("P1", "Line Segment", "postulate", "Draw a straight line between two points.")
    assert node.node_id == "P1"
    assert node.title == "Line Segment"
    assert node.category == "postulate"
    assert node.statement == "Draw a straight line between two points."
    assert repr(node) == "ProofNode(node_id='P1', category='postulate')"

    with pytest.raises(DependencyGraphError):
        ProofNode("   ", "Title", "postulate", "Stmt")
    with pytest.raises(DependencyGraphError):
        ProofNode("P1", "Title", "invalid_cat", "Stmt")


def test_graph_dependencies_levels_and_ancestors():
    g = DependencyGraph()
    p1 = ProofNode("P1", "Postulate 1", "postulate", "Join two points.")
    p3 = ProofNode("P3", "Postulate 3", "postulate", "Draw a circle.")
    i1 = ProofNode("I.1", "Equilateral Triangle", "proposition", "Construct equilateral triangle.")
    i2 = ProofNode("I.2", "Copy Segment", "proposition", "Place equal straight line at point.")

    for n in (p1, p3, i1, i2):
        g.add_node(n)

    g.add_dependency("P1", "I.1")
    g.add_dependency("P3", "I.1")
    g.add_dependency("I.1", "I.2")
    g.add_dependency("P1", "I.2")

    assert [n.node_id for n in g.nodes()] == ["I.1", "I.2", "P1", "P3"]
    assert g.roots() == ["P1", "P3"]
    assert g.prerequisites_of("I.1") == ["P1", "P3"]
    assert g.dependents_of("P1") == ["I.1", "I.2"]
    assert g.all_ancestors("I.2") == ["I.1", "P1", "P3"]
    assert g.topological_levels() == [["P1", "P3"], ["I.1"], ["I.2"]]


def test_graph_error_and_cycle_prevention():
    g = DependencyGraph()
    p1 = ProofNode("P1", "Postulate 1", "postulate", "Join two points.")
    i1 = ProofNode("I.1", "Equilateral Triangle", "proposition", "Construct triangle.")
    g.add_node(p1)
    g.add_node(i1)
    g.add_dependency("P1", "I.1")

    with pytest.raises(DependencyGraphError):
        g.add_node("not a node")  # type: ignore[arg-type]
    with pytest.raises(DependencyGraphError):
        g.add_node(p1)
    with pytest.raises(DependencyGraphError):
        g.get_node("MISSING")
    with pytest.raises(DependencyGraphError):
        g.add_dependency("P1", "P1")
    with pytest.raises(DependencyGraphError):
        g.add_dependency("I.1", "P1")