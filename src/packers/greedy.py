"""
Greedy packing algorithms for Christmas trees.
"""

import numpy as np
from typing import List, Tuple, Optional
import random
from ..geometry import ChristmasTree, check_collisions, calculate_square_side


class GreedyPacker:
    """Greedy packing algorithm with multiple strategies."""
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize greedy packer.
        
        Args:
            seed: Random seed for reproducibility
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def pack(self, n: int, strategy: str = "largest_first", 
             num_restarts: int = 1) -> List[ChristmasTree]:
        """
        Pack n trees using greedy strategy.
        
        Args:
            n: Number of trees to pack
            strategy: Ordering strategy ("largest_first", "random", "boundary_first")
            num_restarts: Number of random restarts (for random strategy)
            
        Returns:
            List of packed ChristmasTree instances
        """
        best_trees = []
        best_score = float('inf')
        
        for restart in range(num_restarts):
            trees = self._pack_once(n, strategy)
            score = calculate_square_side(trees)
            
            if score < best_score:
                best_score = score
                best_trees = trees
        
        return best_trees
    
    def _pack_once(self, n: int, strategy: str) -> List[ChristmasTree]:
        """Single packing attempt."""
        if n == 1:
            # Single tree at origin
            return [ChristmasTree(0, 0, 0)]
        
        # Start with first tree at origin
        trees = [ChristmasTree(0, 0, 0)]
        
        # Place remaining trees
        for i in range(1, n):
            placed = False
            attempts = 0
            max_attempts = 100
            
            while not placed and attempts < max_attempts:
                # Generate candidate position
                x, y, deg = self._generate_candidate_position(trees, strategy)
                
                # Create candidate tree
                candidate = ChristmasTree(x, y, deg)
                
                # Check for collisions
                has_collision = False
                for existing in trees:
                    if candidate.collides_with(existing):
                        has_collision = True
                        break
                
                if not has_collision:
                    trees.append(candidate)
                    placed = True
                else:
                    attempts += 1
            
            if not placed:
                # Fallback: place in a compact grid pattern within bounds
                idx = len(trees)
                grid_size = int(np.ceil(np.sqrt(n)))
                row = idx // grid_size
                col = idx % grid_size
                spacing = min(1.0, 180.0 / grid_size)  # Adjust spacing to fit in ±90 range
                x = col * spacing - (grid_size - 1) * spacing / 2
                y = row * spacing - (grid_size - 1) * spacing / 2
                # Clamp to safe bounds
                x = np.clip(x, -95, 95)
                y = np.clip(y, -95, 95)
                deg = np.random.uniform(0, 360)
                trees.append(ChristmasTree(x, y, deg))
        
        return trees
    
    def _generate_candidate_position(self, trees: List[ChristmasTree], 
                                     strategy: str) -> Tuple[float, float, float]:
        """
        Generate a candidate position for the next tree.
        
        Args:
            trees: Currently placed trees
            strategy: Placement strategy
            
        Returns:
            (x, y, deg) tuple
        """
        if strategy == "random":
            # Random position in bounded circle
            max_radius = 95.0
            radius = min(np.sqrt(len(trees)) * 0.5, max_radius)
            angle = np.random.uniform(0, 2 * np.pi)
            x = radius * np.cos(angle)
            y = radius * np.sin(angle)
            deg = np.random.uniform(0, 360)
            
        elif strategy == "spiral":
            # Spiral placement (constrained to ±100 bounds)
            idx = len(trees)
            angle = idx * 0.5
            # Scale radius to fit within bounds (leaving margin for tree size)
            max_radius = 99.0  # Leave 1 unit margin
            radius = min(0.3 * np.sqrt(idx), max_radius)
            x = radius * np.cos(angle)
            y = radius * np.sin(angle)
            deg = np.random.uniform(0, 360)
            
        elif strategy == "grid":
            # Grid placement (bounded)
            idx = len(trees)
            grid_size = int(np.ceil(np.sqrt(idx + 1)))
            row = idx // grid_size
            col = idx % grid_size
            spacing = min(1.0, 180.0 / grid_size)  # Fit in ±90 range
            x = col * spacing - (grid_size - 1) * spacing / 2
            y = row * spacing - (grid_size - 1) * spacing / 2
            x = np.clip(x, -95, 95)
            y = np.clip(y, -95, 95)
            deg = 0
            
        else:  # largest_first, boundary_first
            # Place near existing trees
            if len(trees) == 0:
                return (0, 0, 0)
            
            # Pick a random existing tree
            ref_tree = random.choice(trees)
            
            # Place nearby with random offset
            angle = np.random.uniform(0, 2 * np.pi)
            distance = 0.4 + np.random.uniform(0, 0.2)
            x = ref_tree.x + distance * np.cos(angle)
            y = ref_tree.y + distance * np.sin(angle)
            deg = np.random.uniform(0, 360)
        
        return (x, y, deg)


class CompactPacker:
    """More sophisticated packing using density-aware placement."""
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def pack(self, n: int) -> List[ChristmasTree]:
        """
        Pack n trees with focus on compactness.
        
        Args:
            n: Number of trees to pack
            
        Returns:
            List of packed ChristmasTree instances
        """
        if n == 1:
            return [ChristmasTree(0, 0, 0)]
        
        trees = []
        
        # Use hexagonal close packing as inspiration
        for i in range(n):
            if i == 0:
                trees.append(ChristmasTree(0, 0, 0))
            else:
                # Find best position with smallest bounding box increase
                best_pos = self._find_best_position(trees)
                trees.append(ChristmasTree(*best_pos))
        
        return trees
    
    def _find_best_position(self, trees: List[ChristmasTree]) -> Tuple[float, float, float]:
        """
        Find position that minimizes bounding box growth.
        
        Args:
            trees: Currently placed trees
            
        Returns:
            (x, y, deg) tuple
        """
        best_pos = None
        best_size = float('inf')
        
        # Try positions around each existing tree
        for tree in trees:
            for angle in np.linspace(0, 2 * np.pi, 12):
                for distance in [0.3, 0.4, 0.5]:
                    for deg in [0, 90, 180, 270]:
                        x = tree.x + distance * np.cos(angle)
                        y = tree.y + distance * np.sin(angle)
                        
                        candidate = ChristmasTree(x, y, deg)
                        
                        # Check collision
                        has_collision = False
                        for existing in trees:
                            if candidate.collides_with(existing):
                                has_collision = True
                                break
                        
                        if not has_collision:
                            # Calculate size with this candidate
                            temp_trees = trees + [candidate]
                            size = calculate_square_side(temp_trees)
                            
                            if size < best_size:
                                best_size = size
                                best_pos = (x, y, deg)
        
        # Fallback if no position found
        if best_pos is None:
            x = len(trees) * 0.6
            y = 0
            deg = 0
            best_pos = (x, y, deg)
        
        return best_pos


def pack_trees_greedy(n: int, strategy: str = "spiral", 
                      seed: Optional[int] = None) -> List[ChristmasTree]:
    """
    Convenience function for greedy packing.
    
    Args:
        n: Number of trees to pack
        strategy: Packing strategy
        seed: Random seed
        
    Returns:
        List of packed trees
    """
    packer = GreedyPacker(seed=seed)
    return packer.pack(n, strategy=strategy)


def pack_trees_compact(n: int, seed: Optional[int] = None) -> List[ChristmasTree]:
    """
    Convenience function for compact packing.
    
    Args:
        n: Number of trees to pack
        seed: Random seed
        
    Returns:
        List of packed trees
    """
    packer = CompactPacker(seed=seed)
    return packer.pack(n)
