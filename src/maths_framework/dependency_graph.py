"""Custom Directed Acyclic Graph (DAG) for Euclid's Elements proof dependencies."""

from typing import Dict, List, Set

from src.maths_framework.exceptions import DependencyGraphError

VALID_CATEGORIES = frozenset({"postulate", "common_notion", "proposition"})


class ProofNode:
    """Immutable node representing a postulate, common notion, or proposition."""

    def __init__(self, node_id: str, title: str, category: str, statement: str) -> None:
        """Initialize and validate a proof node."""
        for value, name in (
            (node_id, "node_id"),
            (title, "title"),
            (statement, "statement"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise DependencyGraphError(f"{name} must be a non-empty string.")
        if category not in VALID_CATEGORIES:
            raise DependencyGraphError(
                f"category must be one of {sorted(VALID_CATEGORIES)}."
            )
        self._node_id = node_id.strip()
        self._title = title.strip()
        self._category = category
        self._statement = statement.strip()

    @property
    def node_id(self) -> str:
        """Return the unique identifier (e.g., 'P1', 'I.1')."""
        return self._node_id

    @property
    def title(self) -> str:
        """Return the short descriptive title of the construction."""
        return self._title

    @property
    def category(self) -> str:
        """Return the classification ('postulate', 'common_notion', or 'proposition')."""
        return self._category

    @property
    def statement(self) -> str:
        """Return the formal geometric statement."""
        return self._statement

    def __repr__(self) -> str:
        """Return an unambiguous developer representation."""
        return f"ProofNode(node_id={self._node_id!r}, category={self._category!r})"


class DependencyGraph:
    """Directed Acyclic Graph storing dependency relations between Euclidean proofs."""

    def __init__(self) -> None:
        """Initialize an empty dependency graph."""
        self._nodes: Dict[str, ProofNode] = {}
        self._children: Dict[str, Set[str]] = {}
        self._parents: Dict[str, Set[str]] = {}

    def add_node(self, node: ProofNode) -> None:
        """Register a new ProofNode in the graph."""
        if not isinstance(node, ProofNode):
            raise DependencyGraphError("node must be a ProofNode instance.")
        if node.node_id in self._nodes:
            raise DependencyGraphError(f"Duplicate node_id '{node.node_id}'.")
        self._nodes[node.node_id] = node
        self._children[node.node_id] = set()
        self._parents[node.node_id] = set()

    def get_node(self, node_id: str) -> ProofNode:
        """Retrieve a ProofNode by ID or raise DependencyGraphError if missing."""
        if not isinstance(node_id, str) or node_id not in self._nodes:
            raise DependencyGraphError(f"Node '{node_id}' does not exist in the graph.")
        return self._nodes[node_id]

    def nodes(self) -> List[ProofNode]:
        """Return all registered nodes sorted by node_id."""
        return [self._nodes[nid] for nid in sorted(self._nodes)]

    def _can_reach(self, start_id: str, goal_id: str) -> bool:
        """Return True if a directed path exists from start_id to goal_id."""
        visited: Set[str] = {start_id}
        stack = [start_id]
        while stack:
            current = stack.pop()
            if current == goal_id:
                return True
            for child in self._children[current]:
                if child not in visited:
                    visited.add(child)
                    stack.append(child)
        return False

    def add_dependency(self, prerequisite_id: str, target_id: str) -> None:
        """Add a directed edge prerequisite_id -> target_id while forbidding cycles."""
        self.get_node(prerequisite_id)
        self.get_node(target_id)
        if prerequisite_id == target_id:
            raise DependencyGraphError("A proof cannot depend on itself.")
        if self._can_reach(target_id, prerequisite_id):
            raise DependencyGraphError(
                f"Adding edge {prerequisite_id} -> {target_id} would create a cycle."
            )
        self._children[prerequisite_id].add(target_id)
        self._parents[target_id].add(prerequisite_id)

    def prerequisites_of(self, node_id: str) -> List[str]:
        """Return sorted direct prerequisite IDs for node_id."""
        self.get_node(node_id)
        return sorted(self._parents[node_id])

    def dependents_of(self, node_id: str) -> List[str]:
        """Return sorted IDs of proofs that directly depend on node_id."""
        self.get_node(node_id)
        return sorted(self._children[node_id])

    def roots(self) -> List[str]:
        """Return sorted IDs of all root nodes (postulates/primal constructions)."""
        return sorted(nid for nid, parents in self._parents.items() if not parents)

    def all_ancestors(self, node_id: str) -> List[str]:
        """Return a sorted list of all transitive prerequisites for node_id."""
        self.get_node(node_id)
        ancestors: Set[str] = set()
        stack = list(self._parents[node_id])
        while stack:
            parent = stack.pop()
            if parent not in ancestors:
                ancestors.add(parent)
                stack.extend(self._parents[parent])
        return sorted(ancestors)

    def topological_levels(self) -> List[List[str]]:
        """Group node IDs into hierarchy levels starting from roots at level 0."""
        in_degree = {nid: len(self._parents[nid]) for nid in self._nodes}
        current_level = sorted(nid for nid, deg in in_degree.items() if deg == 0)
        levels: List[List[str]] = []

        while current_level:
            levels.append(current_level)
            next_level: List[str] = []
            for nid in current_level:
                for child in sorted(self._children[nid]):
                    in_degree[child] -= 1
                    if in_degree[child] == 0:
                        next_level.append(child)
            current_level = sorted(next_level)

        return levels