"""
Core geometry module for Christmas tree representation and collision detection.
"""

import numpy as np
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate
from typing import Tuple, List


class ChristmasTree:
    """Represents a Christmas tree toy with geometry and placement."""
    
    # EXACT Kaggle dimensions - 3-tier Christmas tree
    TRUNK_WIDTH = 0.15
    TRUNK_HEIGHT = 0.2
    BASE_WIDTH = 0.7      # Bottom tier
    MID_WIDTH = 0.4       # Middle tier  
    TOP_WIDTH = 0.25      # Top tier
    TIP_Y = 0.8
    TIER_1_Y = 0.5
    TIER_2_Y = 0.25
    BASE_Y = 0.0
    
    def __init__(self, x: float = 0.0, y: float = 0.0, deg: float = 0.0):
        """
        Initialize a Christmas tree.
        
        Args:
            x: x-coordinate of the tree center (top of trunk)
            y: y-coordinate of the tree center (top of trunk)
            deg: rotation angle in degrees
        """
        self.x = x
        self.y = y
        self.deg = deg
        self._polygon = None
        
    def get_vertices(self) -> np.ndarray:
        """
        Get the vertices of the 3-tier Christmas tree shape (EXACT Kaggle geometry).
        
        Returns:
            Array of vertices matching Kaggle's tree definition
        """
        trunk_w = self.TRUNK_WIDTH
        trunk_h = self.TRUNK_HEIGHT
        base_w = self.BASE_WIDTH
        mid_w = self.MID_WIDTH
        top_w = self.TOP_WIDTH
        tip_y = self.TIP_Y
        tier_1_y = self.TIER_1_Y
        tier_2_y = self.TIER_2_Y
        base_y = self.BASE_Y
        trunk_bottom_y = -trunk_h
        
        # Exact vertices from Kaggle notebook
        vertices = [
            # Tip
            [0.0, tip_y],
            # Right side - Top Tier
            [top_w / 2, tier_1_y],
            [top_w / 4, tier_1_y],
            # Right side - Middle Tier
            [mid_w / 2, tier_2_y],
            [mid_w / 4, tier_2_y],
            # Right side - Bottom Tier
            [base_w / 2, base_y],
            # Right Trunk
            [trunk_w / 2, base_y],
            [trunk_w / 2, trunk_bottom_y],
            # Left Trunk
            [-trunk_w / 2, trunk_bottom_y],
            [-trunk_w / 2, base_y],
            # Left side - Bottom Tier
            [-base_w / 2, base_y],
            # Left side - Middle Tier
            [-mid_w / 4, tier_2_y],
            [-mid_w / 2, tier_2_y],
            # Left side - Top Tier
            [-top_w / 4, tier_1_y],
            [-top_w / 2, tier_1_y],
        ]
        
        return np.array(vertices)
    
    def get_polygon(self) -> Polygon:
        """
        Get the Shapely polygon representing the tree at its current position and rotation.
        
        Returns:
            Shapely Polygon object
        """
        if self._polygon is None:
            vertices = self.get_vertices()
            poly = Polygon(vertices)
            
            # Apply rotation around origin
            if self.deg != 0:
                poly = rotate(poly, self.deg, origin=(0, 0), use_radians=False)
            
            # Apply translation
            if self.x != 0 or self.y != 0:
                poly = translate(poly, xoff=self.x, yoff=self.y)
            
            self._polygon = poly
            
        return self._polygon
    
    def invalidate_cache(self):
        """Invalidate cached polygon when position/rotation changes."""
        self._polygon = None
    
    def set_position(self, x: float, y: float, deg: float):
        """Update tree position and rotation."""
        self.x = x
        self.y = y
        self.deg = deg
        self.invalidate_cache()
    
    def get_bounds(self) -> Tuple[float, float, float, float]:
        """
        Get bounding box of the tree.
        
        Returns:
            (min_x, min_y, max_x, max_y)
        """
        poly = self.get_polygon()
        return poly.bounds
    
    def collides_with(self, other: 'ChristmasTree', tolerance: float = 0.0) -> bool:
        """
        Check if this tree collides with another - SIMPLE intersection check.
        
        Returns:
            True if polygons intersect (any overlap at all)
        """
        poly1 = self.get_polygon()
        poly2 = other.get_polygon()
        
        # Simple check - do they intersect at all?
        return poly1.intersects(poly2) and not poly1.touches(poly2)
    
    def __repr__(self):
        return f"ChristmasTree(x={self.x:.4f}, y={self.y:.4f}, deg={self.deg:.4f})"


def check_collisions(trees: List[ChristmasTree]) -> List[Tuple[int, int]]:
    """
    Check for collisions among a list of trees.
    
    Args:
        trees: List of ChristmasTree instances
        
    Returns:
        List of tuples (i, j) indicating colliding tree pairs
    """
    collisions = []
    n = len(trees)
    
    for i in range(n):
        for j in range(i + 1, n):
            if trees[i].collides_with(trees[j]):
                collisions.append((i, j))
    
    return collisions


def calculate_bounding_box(trees: List[ChristmasTree]) -> Tuple[float, float, float, float]:
    """
    Calculate the bounding box for a list of trees.
    
    Args:
        trees: List of ChristmasTree instances
        
    Returns:
        (min_x, min_y, max_x, max_y)
    """
    if not trees:
        return (0, 0, 0, 0)
    
    min_x = float('inf')
    min_y = float('inf')
    max_x = float('-inf')
    max_y = float('-inf')
    
    for tree in trees:
        bounds = tree.get_bounds()
        min_x = min(min_x, bounds[0])
        min_y = min(min_y, bounds[1])
        max_x = max(max_x, bounds[2])
        max_y = max(max_y, bounds[3])
    
    return (min_x, min_y, max_x, max_y)


def calculate_square_side(trees: List[ChristmasTree]) -> float:
    """
    Calculate the minimum square side length that contains all trees.
    
    Args:
        trees: List of ChristmasTree instances
        
    Returns:
        Side length of the square bounding box
    """
    min_x, min_y, max_x, max_y = calculate_bounding_box(trees)
    width = max_x - min_x
    height = max_y - min_y
    return max(width, height)


def normalize_positions(trees: List[ChristmasTree]) -> None:
    """
    Normalize tree positions to center the bounding box at origin.
    This helps with numerical stability and formatting.
    
    Args:
        trees: List of ChristmasTree instances (modified in place)
    """
    if not trees:
        return
    
    min_x, min_y, max_x, max_y = calculate_bounding_box(trees)
    
    # Center of bounding box
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    
    # Shift all trees
    for tree in trees:
        tree.x -= center_x
        tree.y -= center_y
        tree.invalidate_cache()


def fast_polygon_collision(verts1: np.ndarray, verts2: np.ndarray) -> bool:
    """
    Fast polygon collision detection using separating axis theorem.
    Optimized with Numba for speed.
    
    Args:
        verts1: Vertices of first polygon (Nx2 array)
        verts2: Vertices of second polygon (Nx2 array)
        
    Returns:
        True if polygons collide, False otherwise
    """
    # This is a placeholder for a fast implementation
    # For now, we'll use Shapely which is more reliable
    # Can be optimized later if needed
    return True  # Conservative approach


def trees_to_numpy(trees: List[ChristmasTree]) -> np.ndarray:
    """
    Convert list of trees to numpy array for batch operations.
    
    Args:
        trees: List of ChristmasTree instances
        
    Returns:
        Nx3 array of [x, y, deg] values
    """
    return np.array([[t.x, t.y, t.deg] for t in trees])


def numpy_to_trees(arr: np.ndarray) -> List[ChristmasTree]:
    """
    Convert numpy array to list of ChristmasTree instances.
    
    Args:
        arr: Nx3 array of [x, y, deg] values
        
    Returns:
        List of ChristmasTree instances
    """
    return [ChristmasTree(x, y, deg) for x, y, deg in arr]
