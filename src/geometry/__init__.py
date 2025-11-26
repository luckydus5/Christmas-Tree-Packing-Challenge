"""Geometry module initialization."""

from .tree import (
    ChristmasTree,
    check_collisions,
    calculate_bounding_box,
    calculate_square_side,
    normalize_positions,
    trees_to_numpy,
    numpy_to_trees,
)

__all__ = [
    'ChristmasTree',
    'check_collisions',
    'calculate_bounding_box',
    'calculate_square_side',
    'normalize_positions',
    'trees_to_numpy',
    'numpy_to_trees',
]
