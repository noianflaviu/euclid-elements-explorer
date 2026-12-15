"""Domain models and service exceptions for Euclid's Elements Explorer."""

from dataclasses import dataclass
from typing import Tuple

from src.maths_framework.dependency_graph import ProofNode
from src.maths_framework.geometry2d import Circle2D, Point2D


class EuclidServiceError(Exception):
    """Base exception for Euclid explorer service-layer errors."""


class ConstructionInputError(EuclidServiceError, ValueError):
    """Raised when GUI inputs, point coordinates, or playback parameters are invalid."""


@dataclass(frozen=True)
class PointDraw:
    """Labeled 2D point marker to render on the construction canvas."""

    label: str
    point: Point2D
    color: str = "#38bdf8"


@dataclass(frozen=True)
class SegmentDraw:
    """Straight line segment connecting two 2D points."""

    p1: Point2D
    p2: Point2D
    color: str = "#f8fafc"
    dashed: bool = False
    width: int = 2


@dataclass(frozen=True)
class CircleDraw:
    """Compass circle primitive to render on the construction canvas."""

    circle: Circle2D
    color: str = "#64748b"
    dashed: bool = True


@dataclass(frozen=True)
class ConstructionStep:
    """Single animated step inside a Euclidean proof construction."""

    step_number: int
    title: str
    explanation: str
    reference: str
    points: Tuple[PointDraw, ...] = ()
    segments: Tuple[SegmentDraw, ...] = ()
    circles: Tuple[CircleDraw, ...] = ()


@dataclass(frozen=True)
class ProofDetail:
    """Full detail view payload for a selected postulate or proposition."""

    node: ProofNode
    prerequisites: Tuple[str, ...]
    dependents: Tuple[str, ...]
    ancestors: Tuple[str, ...]
    steps: Tuple[ConstructionStep, ...]
