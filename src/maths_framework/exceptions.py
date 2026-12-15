"""Custom exceptions for the Euclidean geometry and dependency graph framework."""


class EuclidFrameworkError(Exception):
    """Base exception for all custom mathematics framework errors."""


class InvalidGeometryError(EuclidFrameworkError, ValueError):
    """Raised when geometric parameters are non-numeric, non-finite, or invalid."""


class DegenerateConstructionError(EuclidFrameworkError, ValueError):
    """Raised when a geometric construction is degenerate (e.g., identical points)."""


class DependencyGraphError(EuclidFrameworkError, ValueError):
    """Raised on invalid graph operations, missing nodes, or cyclic dependencies."""