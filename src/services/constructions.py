"""Ruler-and-compass construction builders for Euclid's Elements (Book I)."""

import math
from typing import Callable, Dict, List, Sequence, Tuple

from src.maths_framework.dependency_graph import DependencyGraph, ProofNode
from src.maths_framework.geometry2d import Circle2D, Line2D, Point2D
from src.services.models import (
    CircleDraw,
    ConstructionInputError,
    ConstructionStep,
    PointDraw,
    SegmentDraw,
)

CATALOG_SPEC: Tuple[Tuple[str, str, str, str, Tuple[str, ...]], ...] = (
    ("P1", "Postulate 1: Straight Line", "postulate", "To draw a straight line from any point to any point.", ()),
    ("P2", "Postulate 2: Extend Line", "postulate", "To produce a finite straight line continuously in a straight line.", ()),
    ("P3", "Postulate 3: Circle", "postulate", "To describe a circle with any center and distance (radius).", ()),
    ("CN1", "Common Notion 1: Transitivity", "common_notion", "Things which are equal to the same thing are also equal to one another.", ()),
    ("I.1", "Prop I.1: Equilateral Triangle", "proposition", "On a given finite straight line AB, construct an equilateral triangle.", ("P1", "P3", "CN1")),
    ("I.2", "Prop I.2: Copy Segment to Point", "proposition", "Place at a given point P a straight line equal to a given straight line AB.", ("P1", "P2", "P3", "CN1", "I.1")),
    ("I.3", "Prop I.3: Cut Equal Segment", "proposition", "From the greater of two unequal lines, cut off a segment equal to the lesser.", ("P3", "CN1", "I.2")),
    ("I.9", "Prop I.9: Bisect an Angle", "proposition", "To bisect a given rectilinear angle BAC.", ("P1", "P3", "I.1", "I.3")),
    ("I.10", "Prop I.10: Bisect a Segment", "proposition", "To bisect a given finite straight line AB at its exact midpoint.", ("P1", "P3", "I.1", "I.9")),
    ("I.11", "Prop I.11: Perpendicular from Point", "proposition", "Draw a straight line at right angles to a given line from a point on it.", ("P1", "P2", "P3", "I.1", "I.3")),
    ("I.12", "Prop I.12: Drop Perpendicular", "proposition", "To a given infinite straight line, from a point not on it, draw a perpendicular.", ("P1", "P3", "I.10")),
    ("I.46", "Prop I.46: Construct a Square", "proposition", "On a given straight line AB, describe a square ABCD.", ("P1", "P3", "I.3", "I.11")),
)


def build_elements_graph() -> DependencyGraph:
    """Build and return the complete Book I dependency DAG."""
    graph = DependencyGraph()
    for node_id, title, category, statement, _prereqs in CATALOG_SPEC:
        graph.add_node(ProofNode(node_id, title, category, statement))
    for node_id, _t, _c, _s, prereqs in CATALOG_SPEC:
        for req in prereqs:
            graph.add_dependency(req, node_id)
    return graph


def _basis(a: Point2D, b: Point2D) -> Tuple[float, float, float, float, float]:
    """Return (dist, ux, uy, nx, ny) unit tangent and left-normal vectors of segment AB."""
    d = a.distance_to(b)
    ux, uy = (b.x - a.x) / d, (b.y - a.y) / d
    return d, ux, uy, -uy, ux


def _pick_ray(pts: Sequence[Point2D], origin: Point2D, dx: float, dy: float) -> Point2D:
    """Return the point furthest along direction (dx, dy) from origin."""
    return max(pts, key=lambda p: (p.x - origin.x) * dx + (p.y - origin.y) * dy)


def _pick_farther(pts: Sequence[Point2D], ref: Point2D) -> Point2D:
    """Return the point with the largest Euclidean distance from ref."""
    return max(pts, key=lambda p: p.distance_to(ref))


def _build_p1(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    return [
        ConstructionStep(1, "Given Points A and B", "Place two distinct Euclidean points A and B.", "Given", points=(PointDraw("A", a), PointDraw("B", b))),
        ConstructionStep(2, "Draw Segment AB", "Apply Postulate 1 to join A and B with a unique straight segment.", "P1", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#4ade80", False, 3),)),
    ]


def _build_p2(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, ux, uy, _, _ = _basis(a, b)
    ext_left = a.translate(-0.65 * d * ux, -0.65 * d * uy)
    ext_right = b.translate(0.65 * d * ux, 0.65 * d * uy)
    return [
        ConstructionStep(1, "Given Finite Segment AB", "Start from the finite straight line segment AB.", "P1", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#f8fafc", False, 3),)),
        ConstructionStep(2, "Extend Continuously", "Apply Postulate 2 to extend AB continuously in both directions.", "P2", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(ext_left, ext_right, "#38bdf8", True, 2), SegmentDraw(a, b, "#4ade80", False, 3))),
    ]


def _build_p3(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    circle = Circle2D.from_center_and_point(a, b)
    return [
        ConstructionStep(1, "Center A & Radius Point B", "Choose center A and boundary point B defining radius |AB|.", "Given", points=(PointDraw("A", a, "#facc15"), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#94a3b8", True, 2),)),
        ConstructionStep(2, "Describe Circle (A, AB)", "Apply Postulate 3 to sweep the circle centered at A through B.", "P3", points=(PointDraw("A", a, "#facc15"), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#facc15", False, 2),), circles=(CircleDraw(circle, "#4ade80", False),)),
    ]


def _build_cn1(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, _, _, nx, ny = _basis(a, b)
    c1, c2 = Circle2D.from_center_and_point(a, b), Circle2D.from_center_and_point(b, a)
    p_top = a.translate(nx * d, ny * d)
    q_top = b.translate(nx * d, ny * d)
    return [
        ConstructionStep(1, "Common Reference AB", "Start with common segment AB shared by both comparisons.", "Given", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#facc15", False, 3),)),
        ConstructionStep(2, "Equal Radii AC = AB & BD = AB", "Sweep circles centered at A and B with radius |AB|.", "P3", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", p_top), PointDraw("D", q_top)), segments=(SegmentDraw(a, b, "#facc15", False, 2), SegmentDraw(a, p_top, "#38bdf8", False, 2), SegmentDraw(b, q_top, "#38bdf8", False, 2)), circles=(CircleDraw(c1), CircleDraw(c2))),
        ConstructionStep(3, "Conclude AC = BD", "By Common Notion 1, since AC = AB and BD = AB, we conclude AC = BD.", "CN1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", p_top, "#4ade80"), PointDraw("D", q_top, "#4ade80")), segments=(SegmentDraw(a, b, "#94a3b8", True, 1), SegmentDraw(a, p_top, "#4ade80", False, 3), SegmentDraw(b, q_top, "#4ade80", False, 3)), circles=(CircleDraw(c1), CircleDraw(c2))),
    ]


def _build_i1(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    _, _, _, nx, ny = _basis(a, b)
    c1, c2 = Circle2D.from_center_and_point(a, b), Circle2D.from_center_and_point(b, a)
    c = _pick_ray(c1.intersect_circle(c2), a.midpoint(b), nx, ny)
    return [
        ConstructionStep(1, "Given Segment AB", "Start with the finite straight line segment AB.", "Given", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#f8fafc", False, 3),)),
        ConstructionStep(2, "Circle Centered at A", "With center A and radius AB, draw circle BCD.", "P3", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b),), circles=(CircleDraw(c1, "#38bdf8"),)),
        ConstructionStep(3, "Circle Centered at B", "With center B and radius BA, draw circle ACE; mark intersection C.", "P3", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", c, "#facc15")), segments=(SegmentDraw(a, b),), circles=(CircleDraw(c1, "#38bdf8"), CircleDraw(c2, "#a78bfa"))),
        ConstructionStep(4, "Complete Equilateral Triangle ABC", "Join CA and CB. Since CA = AB and CB = AB, triangle ABC is equilateral (CN1).", "P1, CN1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", c, "#4ade80")), segments=(SegmentDraw(a, b, "#4ade80", False, 3), SegmentDraw(a, c, "#4ade80", False, 3), SegmentDraw(b, c, "#4ade80", False, 3)), circles=(CircleDraw(c1), CircleDraw(c2))),
    ]


def _build_i2(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, ux, uy, nx, ny = _basis(a, b)
    p = a.translate((-0.35 * ux + 0.8 * nx) * d, (-0.35 * uy + 0.8 * ny) * d)
    c_pa, c_ap = Circle2D.from_center_and_point(p, a), Circle2D.from_center_and_point(a, p)
    apex_d = _pick_farther(c_pa.intersect_circle(c_ap), b)
    c_ab = Circle2D.from_center_and_point(a, b)
    g = _pick_ray(c_ab.intersect_line(Line2D(apex_d, a)), a, a.x - apex_d.x, a.y - apex_d.y)
    c_dg = Circle2D.from_center_and_point(apex_d, g)
    target_l = _pick_ray(c_dg.intersect_line(Line2D(apex_d, p)), p, p.x - apex_d.x, p.y - apex_d.y)
    return [
        ConstructionStep(1, "Given Segment AB & Point P", "Join target point P to endpoint A via Postulate 1.", "P1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("P", p, "#facc15")), segments=(SegmentDraw(a, b, "#f8fafc", False, 3), SegmentDraw(p, a, "#94a3b8", True, 2))),
        ConstructionStep(2, "Equilateral Triangle PAD", "Construct equilateral triangle PAD on segment PA using Prop I.1.", "I.1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("P", p, "#facc15"), PointDraw("D", apex_d)), segments=(SegmentDraw(a, b), SegmentDraw(p, a), SegmentDraw(apex_d, a, "#38bdf8"), SegmentDraw(apex_d, p, "#38bdf8"))),
        ConstructionStep(3, "Circle (A, AB) & Ray DA", "Sweep circle (A, AB) and extend DA to intersect it at G (so AG = AB).", "P2, P3", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("P", p), PointDraw("D", apex_d), PointDraw("G", g, "#facc15")), segments=(SegmentDraw(a, b), SegmentDraw(apex_d, g, "#38bdf8", True), SegmentDraw(apex_d, p, "#38bdf8")), circles=(CircleDraw(c_ab, "#38bdf8"),)),
        ConstructionStep(4, "Circle (D, DG) Cuts Ray DP at L", "Sweep circle (D, DG) to meet extended DP at L. By CN1, PL = AG = AB.", "P3, CN1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("P", p, "#4ade80"), PointDraw("D", apex_d), PointDraw("G", g), PointDraw("L", target_l, "#4ade80")), segments=(SegmentDraw(a, b, "#f8fafc", False, 2), SegmentDraw(apex_d, g, "#64748b", True), SegmentDraw(apex_d, target_l, "#64748b", True), SegmentDraw(p, target_l, "#4ade80", False, 3)), circles=(CircleDraw(c_ab), CircleDraw(c_dg, "#a78bfa"))),
    ]


def _build_i3(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, ux, uy, nx, ny = _basis(a, b)
    c_end = a.translate(1.45 * d * ux, 1.45 * d * uy)
    lesser_p = a.translate(nx * 0.9 * d, ny * 0.9 * d)
    lesser_q = lesser_p.translate(0.65 * d * ux, 0.65 * d * uy)
    copied_f = a.translate(0.65 * d * nx, 0.65 * d * ny)
    c_cut = Circle2D.from_center_and_point(a, copied_f)
    e_cut = _pick_ray(c_cut.intersect_line(Line2D(a, c_end)), a, ux, uy)
    return [
        ConstructionStep(1, "Greater Line AC & Lesser Line PQ", "Start with unequal segments AC (greater) and PQ (lesser).", "Given", points=(PointDraw("A", a), PointDraw("C", c_end), PointDraw("P", lesser_p), PointDraw("Q", lesser_q)), segments=(SegmentDraw(a, c_end, "#f8fafc", False, 3), SegmentDraw(lesser_p, lesser_q, "#facc15", False, 3))),
        ConstructionStep(2, "Transfer PQ to Point A", "Use Prop I.2 to place segment AF = PQ starting at point A.", "I.2", points=(PointDraw("A", a), PointDraw("C", c_end), PointDraw("F", copied_f, "#facc15")), segments=(SegmentDraw(a, c_end), SegmentDraw(lesser_p, lesser_q, "#64748b", True), SegmentDraw(a, copied_f, "#facc15", False, 2))),
        ConstructionStep(3, "Cut Segment AE = PQ", "Draw circle (A, AF) to cut AC at E. By CN1, AE = AF = PQ.", "P3, CN1", points=(PointDraw("A", a, "#4ade80"), PointDraw("E", e_cut, "#4ade80"), PointDraw("C", c_end), PointDraw("F", copied_f)), segments=(SegmentDraw(a, c_end, "#64748b", True), SegmentDraw(a, e_cut, "#4ade80", False, 4)), circles=(CircleDraw(c_cut, "#38bdf8"),)),
    ]


def _build_i9(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, ux, uy, nx, ny = _basis(a, b)
    cos60, sin60 = 0.5, math.sqrt(3.0) / 2.0
    rx, ry = cos60 * ux + sin60 * nx, cos60 * uy + sin60 * ny
    c_ray = a.translate(d * rx, d * ry)
    c_arc = Circle2D(a, 0.72 * d)
    pt_d = _pick_ray(c_arc.intersect_line(Line2D(a, b)), a, ux, uy)
    pt_e = _pick_ray(c_arc.intersect_line(Line2D(a, c_ray)), a, rx, ry)
    cd, ce = Circle2D.from_center_and_point(pt_d, pt_e), Circle2D.from_center_and_point(pt_e, pt_d)
    pt_f = _pick_farther(cd.intersect_circle(ce), a)
    return [
        ConstructionStep(1, "Given Angle BAC", "Start with rectilinear angle BAC formed by rays AB and AC.", "Given", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", c_ray)), segments=(SegmentDraw(a, b, "#f8fafc", False, 3), SegmentDraw(a, c_ray, "#f8fafc", False, 3))),
        ConstructionStep(2, "Cut Equal Lengths AD = AE", "Draw circle centered at A cutting AB at D and AC at E (Prop I.3).", "P3, I.3", points=(PointDraw("A", a), PointDraw("D", pt_d, "#facc15"), PointDraw("E", pt_e, "#facc15")), segments=(SegmentDraw(a, b), SegmentDraw(a, c_ray), SegmentDraw(pt_d, pt_e, "#94a3b8", True)), circles=(CircleDraw(c_arc, "#38bdf8"),)),
        ConstructionStep(3, "Equilateral Triangle DEF", "Construct equilateral triangle DEF on chord DE via Prop I.1.", "I.1", points=(PointDraw("A", a), PointDraw("D", pt_d), PointDraw("E", pt_e), PointDraw("F", pt_f, "#facc15")), segments=(SegmentDraw(a, b), SegmentDraw(a, c_ray), SegmentDraw(pt_d, pt_f, "#a78bfa"), SegmentDraw(pt_e, pt_f, "#a78bfa")), circles=(CircleDraw(cd), CircleDraw(ce))),
        ConstructionStep(4, "Draw Angle Bisector AF", "Join AF. By SSS congruence, angle BAF equals angle CAF.", "P1", points=(PointDraw("A", a, "#4ade80"), PointDraw("B", b), PointDraw("C", c_ray), PointDraw("F", pt_f, "#4ade80")), segments=(SegmentDraw(a, b), SegmentDraw(a, c_ray), SegmentDraw(a, pt_f, "#4ade80", False, 3)), circles=(CircleDraw(c_arc),)),
    ]


def _build_i10(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    c1, c2 = Circle2D.from_center_and_point(a, b), Circle2D.from_center_and_point(b, a)
    pts = c1.intersect_circle(c2)
    c_top, d_bot = pts[0], pts[1]
    mid = Line2D(c_top, d_bot).intersect_line(Line2D(a, b))
    assert mid is not None
    return [
        ConstructionStep(1, "Given Segment AB", "Start with finite straight line AB to be bisected.", "Given", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#f8fafc", False, 3),)),
        ConstructionStep(2, "Twin Circles Intersect at C & D", "Draw circles (A, AB) and (B, BA) to locate intersections C and D.", "P3, I.1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", c_top, "#facc15"), PointDraw("D", d_bot, "#facc15")), segments=(SegmentDraw(a, b),), circles=(CircleDraw(c1, "#38bdf8"), CircleDraw(c2, "#a78bfa"))),
        ConstructionStep(3, "Draw Bisector CD", "Join C and D; their line crosses AB at exact midpoint M.", "P1, I.9", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("C", c_top), PointDraw("D", d_bot), PointDraw("M", mid, "#4ade80")), segments=(SegmentDraw(a, b, "#4ade80", False, 3), SegmentDraw(c_top, d_bot, "#38bdf8", True, 2)), circles=(CircleDraw(c1), CircleDraw(c2))),
    ]


def _build_i11(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, ux, uy, nx, ny = _basis(a, b)
    m = a.midpoint(b)
    c_m = Circle2D(m, 0.38 * d)
    pts = c_m.intersect_line(Line2D(a, b))
    pt_d = _pick_ray(pts, m, -ux, -uy)
    pt_e = _pick_ray(pts, m, ux, uy)
    cd, ce = Circle2D.from_center_and_point(pt_d, pt_e), Circle2D.from_center_and_point(pt_e, pt_d)
    pt_f = _pick_ray(cd.intersect_circle(ce), m, nx, ny)
    return [
        ConstructionStep(1, "Line AB & Point M", "Start with line AB and point M located on AB.", "Given", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("M", m, "#facc15")), segments=(SegmentDraw(a, b, "#f8fafc", False, 3),)),
        ConstructionStep(2, "Symmetric Points D and E", "Sweep circle centered at M to mark equidistant points D and E on AB.", "P3, I.3", points=(PointDraw("M", m), PointDraw("D", pt_d, "#facc15"), PointDraw("E", pt_e, "#facc15")), segments=(SegmentDraw(a, b),), circles=(CircleDraw(c_m, "#38bdf8"),)),
        ConstructionStep(3, "Equilateral Triangle DEF", "Construct equilateral triangle DEF on segment DE via Prop I.1.", "I.1", points=(PointDraw("M", m), PointDraw("D", pt_d), PointDraw("E", pt_e), PointDraw("F", pt_f, "#facc15")), segments=(SegmentDraw(a, b), SegmentDraw(pt_d, pt_f, "#a78bfa"), SegmentDraw(pt_e, pt_f, "#a78bfa")), circles=(CircleDraw(cd), CircleDraw(ce))),
        ConstructionStep(4, "Perpendicular MF at Right Angles", "Join MF. Angles DMF and EMF are equal right angles (90 degrees).", "P1", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("M", m, "#4ade80"), PointDraw("F", pt_f, "#4ade80")), segments=(SegmentDraw(a, b, "#f8fafc", False, 2), SegmentDraw(m, pt_f, "#4ade80", False, 3)), circles=(CircleDraw(cd), CircleDraw(ce))),
    ]


def _build_i12(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, _, _, nx, ny = _basis(a, b)
    p = a.midpoint(b).translate(0.7 * d * nx, 0.7 * d * ny)
    c_p = Circle2D(p, 0.92 * d)
    g, h = c_p.intersect_line(Line2D(a, b))
    cg, ch = Circle2D.from_center_and_point(g, h), Circle2D.from_center_and_point(h, g)
    q = _pick_farther(cg.intersect_circle(ch), p)
    foot = Line2D(p, q).intersect_line(Line2D(a, b))
    assert foot is not None
    return [
        ConstructionStep(1, "Line AB & External Point P", "Start with line AB and point P not lying on AB.", "Given", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("P", p, "#facc15")), segments=(SegmentDraw(a, b, "#f8fafc", False, 3),)),
        ConstructionStep(2, "Circle Centered at P Cuts AB", "Sweep circle centered at P reaching beyond AB to intersect at G and H.", "P3", points=(PointDraw("P", p), PointDraw("G", g, "#facc15"), PointDraw("H", h, "#facc15")), segments=(SegmentDraw(a, b),), circles=(CircleDraw(c_p, "#38bdf8"),)),
        ConstructionStep(3, "Bisect Chord GH to Find Foot H0", "Bisect GH via Prop I.10; join P to midpoint H0 for the exact perpendicular.", "P1, I.10", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("P", p, "#4ade80"), PointDraw("G", g), PointDraw("H", h), PointDraw("H0", foot, "#4ade80")), segments=(SegmentDraw(a, b), SegmentDraw(p, foot, "#4ade80", False, 3)), circles=(CircleDraw(c_p), CircleDraw(cg), CircleDraw(ch))),
    ]


def _build_i46(a: Point2D, b: Point2D) -> List[ConstructionStep]:
    d, ux, uy, nx, ny = _basis(a, b)
    c_ab = Circle2D.from_center_and_point(a, b)
    # Build perpendicular at A via symmetric points along line AB
    p_left = a.translate(-0.5 * d * ux, -0.5 * d * uy)
    p_right = a.translate(0.5 * d * ux, 0.5 * d * uy)
    cl, cr = Circle2D.from_center_and_point(p_left, p_right), Circle2D.from_center_and_point(p_right, p_left)
    perp_ref = _pick_ray(cl.intersect_circle(cr), a, nx, ny)
    pt_d = _pick_ray(c_ab.intersect_line(Line2D(a, perp_ref)), a, nx, ny)
    cb, cd = Circle2D.from_center_and_point(b, a), Circle2D.from_center_and_point(pt_d, a)
    pt_c = _pick_farther(cb.intersect_circle(cd), a)
    return [
        ConstructionStep(1, "Given Base Segment AB", "Start with side AB on which the square will be constructed.", "Given", points=(PointDraw("A", a), PointDraw("B", b)), segments=(SegmentDraw(a, b, "#f8fafc", False, 3),)),
        ConstructionStep(2, "Raise Perpendicular at A & Cut AD = AB", "Erect perpendicular at A (Prop I.11) and cut AD = AB with circle (A, AB).", "I.11, I.3", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("D", pt_d, "#facc15")), segments=(SegmentDraw(a, b), SegmentDraw(a, pt_d, "#38bdf8", False, 2)), circles=(CircleDraw(c_ab, "#38bdf8"),)),
        ConstructionStep(3, "Locate Fourth Vertex C", "Intersect circles (B, AB) and (D, AB) to locate corner C.", "P3", points=(PointDraw("A", a), PointDraw("B", b), PointDraw("D", pt_d), PointDraw("C", pt_c, "#facc15")), segments=(SegmentDraw(a, b), SegmentDraw(a, pt_d)), circles=(CircleDraw(cb, "#a78bfa"), CircleDraw(cd, "#38bdf8"))),
        ConstructionStep(4, "Complete Square ABCD", "Join DC and BC. All four sides equal AB and all angles are right angles.", "P1", points=(PointDraw("A", a, "#4ade80"), PointDraw("B", b, "#4ade80"), PointDraw("C", pt_c, "#4ade80"), PointDraw("D", pt_d, "#4ade80")), segments=(SegmentDraw(a, b, "#4ade80", False, 3), SegmentDraw(b, pt_c, "#4ade80", False, 3), SegmentDraw(pt_c, pt_d, "#4ade80", False, 3), SegmentDraw(pt_d, a, "#4ade80", False, 3)), circles=(CircleDraw(cb), CircleDraw(cd))),
    ]


_BUILDERS: Dict[str, Callable[[Point2D, Point2D], List[ConstructionStep]]] = {
    "P1": _build_p1,
    "P2": _build_p2,
    "P3": _build_p3,
    "CN1": _build_cn1,
    "I.1": _build_i1,
    "I.2": _build_i2,
    "I.3": _build_i3,
    "I.9": _build_i9,
    "I.10": _build_i10,
    "I.11": _build_i11,
    "I.12": _build_i12,
    "I.46": _build_i46,
}


def build_construction_steps(node_id: str, a: Point2D, b: Point2D) -> Tuple[ConstructionStep, ...]:
    """Generate the ordered Euclidean construction steps for a given proof node_id."""
    if node_id not in _BUILDERS:
        raise ConstructionInputError(f"Unknown Euclid construction ID: '{node_id}'.")
    return tuple(_BUILDERS[node_id](a, b))
