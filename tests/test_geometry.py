"""
Unit tests for geometry module.
"""

import pytest
import numpy as np
from src.geometry import (
    ChristmasTree,
    check_collisions,
    calculate_bounding_box,
    calculate_square_side,
    normalize_positions,
)


def test_tree_creation():
    """Test basic tree creation."""
    tree = ChristmasTree(1.0, 2.0, 45.0)
    assert tree.x == 1.0
    assert tree.y == 2.0
    assert tree.deg == 45.0


def test_tree_vertices():
    """Test tree vertex calculation."""
    tree = ChristmasTree(0, 0, 0)
    vertices = tree.get_vertices()
    
    # Should have 7 vertices (triangle + rectangle)
    assert len(vertices) == 7
    assert isinstance(vertices, np.ndarray)


def test_tree_polygon():
    """Test polygon generation."""
    tree = ChristmasTree(0, 0, 0)
    poly = tree.get_polygon()
    
    assert poly is not None
    assert poly.is_valid


def test_collision_detection():
    """Test collision detection between trees."""
    # Two trees at same position should collide
    tree1 = ChristmasTree(0, 0, 0)
    tree2 = ChristmasTree(0, 0, 0)
    
    assert tree1.collides_with(tree2)
    
    # Trees far apart should not collide
    tree3 = ChristmasTree(10, 10, 0)
    assert not tree1.collides_with(tree3)


def test_bounding_box():
    """Test bounding box calculation."""
    trees = [
        ChristmasTree(0, 0, 0),
        ChristmasTree(1, 1, 0),
    ]
    
    min_x, min_y, max_x, max_y = calculate_bounding_box(trees)
    
    assert min_x <= max_x
    assert min_y <= max_y


def test_square_side():
    """Test square side calculation."""
    trees = [ChristmasTree(0, 0, 0)]
    s = calculate_square_side(trees)
    
    # Single tree should have positive side length
    assert s > 0


def test_normalize_positions():
    """Test position normalization."""
    trees = [
        ChristmasTree(0, 0, 0),
        ChristmasTree(2, 2, 0),
    ]
    
    normalize_positions(trees)
    
    # After normalization, center should be closer to origin
    min_x, min_y, max_x, max_y = calculate_bounding_box(trees)
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    
    assert abs(center_x) < 0.01
    assert abs(center_y) < 0.01


def test_check_collisions():
    """Test collision checking for list of trees."""
    # No collisions
    trees = [
        ChristmasTree(0, 0, 0),
        ChristmasTree(5, 5, 0),
    ]
    
    collisions = check_collisions(trees)
    assert len(collisions) == 0
    
    # With collisions
    trees_collision = [
        ChristmasTree(0, 0, 0),
        ChristmasTree(0, 0, 90),  # Same position, different rotation
    ]
    
    collisions = check_collisions(trees_collision)
    assert len(collisions) > 0
