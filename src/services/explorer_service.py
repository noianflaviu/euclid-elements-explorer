"""Master/Detail service orchestrating Euclid's Elements dependency DAG and step playback."""

from typing import List, Optional, Tuple

from src.maths_framework.dependency_graph import DependencyGraph, ProofNode
from src.maths_framework.geometry2d import Point2D
from src.services.constructions import build_construction_steps, build_elements_graph
from src.services.models import ConstructionInputError, ConstructionStep, ProofDetail
from src.services.validator import ConstructionValidator


class EuclidExplorerService:
    """Manages the Book I proof dependency tree, active proof detail, and animation state."""

    def __init__(
        self,
        point_a: Optional[Point2D] = None,
        point_b: Optional[Point2D] = None,
        initial_proof_id: str = "I.1",
    ) -> None:
        """Initialize the service with the Book I DAG and validated base segment AB."""
        self._graph: DependencyGraph = build_elements_graph()
        a = Point2D(-1.5, -0.5) if point_a is None else point_a
        b = Point2D(1.5, -0.5) if point_b is None else point_b
        self._point_a, self._point_b = ConstructionValidator.validate_base_points(a, b)
        self._selected_id: str = ""
        self._active_detail: Optional[ProofDetail] = None
        self._step_index: int = 0
        self.select_proof(initial_proof_id)

    @property
    def graph(self) -> DependencyGraph:
        """Return the underlying Book I DependencyGraph."""
        return self._graph

    @property
    def base_points(self) -> Tuple[Point2D, Point2D]:
        """Return the current validated base segment endpoints (A, B)."""
        return self._point_a, self._point_b

    @property
    def selected_id(self) -> str:
        """Return the currently selected proof node ID."""
        return self._selected_id

    @property
    def active_detail(self) -> ProofDetail:
        """Return the full ProofDetail for the currently selected proof."""
        assert self._active_detail is not None
        return self._active_detail

    @property
    def step_index(self) -> int:
        """Return the 0-based index of the active animation step."""
        return self._step_index

    def current_step(self) -> ConstructionStep:
        """Return the ConstructionStep at the current playback index."""
        return self.active_detail.steps[self._step_index]

    def total_steps(self) -> int:
        """Return the total number of steps in the active construction."""
        return len(self.active_detail.steps)

    def _rebuild_detail(self) -> None:
        """Rebuild the active ProofDetail using current base points."""
        node = self._graph.get_node(self._selected_id)
        steps = build_construction_steps(self._selected_id, self._point_a, self._point_b)
        self._active_detail = ProofDetail(
            node=node,
            prerequisites=tuple(self._graph.prerequisites_of(self._selected_id)),
            dependents=tuple(self._graph.dependents_of(self._selected_id)),
            ancestors=tuple(self._graph.all_ancestors(self._selected_id)),
            steps=steps,
        )

    def select_proof(self, node_id: str) -> ProofDetail:
        """Select a proof by node_id, rebuild its construction, and reset playback to step 0."""
        if not isinstance(node_id, str) or not node_id.strip():
            raise ConstructionInputError("node_id must be a non-empty string.")
        clean_id = node_id.strip()
        if clean_id not in {n.node_id for n in self._graph.nodes()}:
            raise ConstructionInputError(f"Proof '{clean_id}' does not exist in Book I catalog.")
        self._selected_id = clean_id
        self._step_index = 0
        self._rebuild_detail()
        return self.active_detail

    def update_base_points(self, point_a: Point2D, point_b: Point2D) -> ProofDetail:
        """Validate and apply new base points (A, B), preserving the current step index."""
        self._point_a, self._point_b = ConstructionValidator.validate_base_points(point_a, point_b)
        self._rebuild_detail()
        return self.active_detail

    def next_step(self) -> ConstructionStep:
        """Advance playback by one step (clamped at the final step)."""
        if self._step_index < self.total_steps() - 1:
            self._step_index += 1
        return self.current_step()

    def prev_step(self) -> ConstructionStep:
        """Rewind playback by one step (clamped at step 0)."""
        if self._step_index > 0:
            self._step_index -= 1
        return self.current_step()

    def reset_steps(self) -> ConstructionStep:
        """Reset playback back to the first step (index 0)."""
        self._step_index = 0
        return self.current_step()

    def set_step(self, index: int) -> ConstructionStep:
        """Jump directly to a validated 0-based step index."""
        if isinstance(index, bool) or not isinstance(index, int) or not (0 <= index < self.total_steps()):
            raise ConstructionInputError(
                f"Step index must be an integer between 0 and {self.total_steps() - 1}."
            )
        self._step_index = index
        return self.current_step()

    def is_at_last_step(self) -> bool:
        """Return True if playback has reached the final construction step."""
        return self._step_index == self.total_steps() - 1

    def topological_levels(self) -> List[List[ProofNode]]:
        """Return all Book I nodes grouped into DAG dependency levels for the Master tree."""
        return [
            [self._graph.get_node(nid) for nid in level]
            for level in self._graph.topological_levels()
        ]

    def search_nodes(self, query: str = "", category: str = "all") -> List[ProofNode]:
        """Filter Book I nodes by case-insensitive keyword and optional category."""
        if not isinstance(query, str) or not isinstance(category, str):
            raise ConstructionInputError("query and category must be strings.")
        q = query.strip().lower()
        cat = category.strip().lower()
        if cat not in ("all", "postulate", "common_notion", "proposition"):
            raise ConstructionInputError("category must be all, postulate, common_notion, or proposition.")
        results: List[ProofNode] = []
        for node in self._graph.nodes():
            if cat != "all" and node.category != cat:
                continue
            haystack = f"{node.node_id} {node.title} {node.statement}".lower()
            if not q or q in haystack:
                results.append(node)
        return results

    def export_proof_report(self) -> str:
        """Serialize the active proof's dependencies and step-by-step construction as text."""
        d = self.active_detail
        lines = [
            f"Euclid's Elements — {d.node.title} ({d.node.node_id})",
            f"Category: {d.node.category}",
            f"Statement: {d.node.statement}",
            f"Direct Prerequisites: {', '.join(d.prerequisites) or 'None (Root Axiom)'}",
            f"Full Dependency Chain: {', '.join(d.ancestors) or 'None'}",
            f"Used By: {', '.join(d.dependents) or 'None'}",
            "",
            "Construction Steps:",
        ]
        for step in d.steps:
            lines.append(f"  {step.step_number}. {step.title} [{step.reference}] — {step.explanation}")
        return "\n".join(lines)
