"""
Simulated Annealing optimizer for tree packing.
"""

import numpy as np
from typing import List, Optional, Callable
import random
from ..geometry import ChristmasTree, check_collisions, calculate_square_side
import copy


class SimulatedAnnealing:
    """Simulated Annealing optimizer for packing problems."""
    
    def __init__(self, 
                 initial_temp: float = 10.0,
                 cooling_rate: float = 0.95,
                 iterations_per_temp: int = 100,
                 min_temp: float = 0.01,
                 max_iterations: int = 50000,
                 seed: Optional[int] = None):
        """
        Initialize SA optimizer.
        
        Args:
            initial_temp: Starting temperature
            cooling_rate: Temperature reduction factor (0 < rate < 1)
            iterations_per_temp: Iterations at each temperature
            min_temp: Minimum temperature (stopping criterion)
            max_iterations: Maximum total iterations
            seed: Random seed
        """
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate
        self.iterations_per_temp = iterations_per_temp
        self.min_temp = min_temp
        self.max_iterations = max_iterations
        
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def optimize(self, initial_trees: List[ChristmasTree]) -> List[ChristmasTree]:
        """
        Optimize tree packing using simulated annealing.
        
        Args:
            initial_trees: Initial tree configuration
            
        Returns:
            Optimized list of trees
        """
        current = [copy.deepcopy(tree) for tree in initial_trees]
        current_score = calculate_square_side(current)
        
        best = [copy.deepcopy(tree) for tree in current]
        best_score = current_score
        
        temp = self.initial_temp
        iteration = 0
        
        while temp > self.min_temp and iteration < self.max_iterations:
            for _ in range(self.iterations_per_temp):
                # Generate neighbor
                neighbor = self._generate_neighbor(current)
                
                # Check for collisions
                if len(check_collisions(neighbor)) > 0:
                    continue  # Skip invalid configurations
                
                # Calculate score
                neighbor_score = calculate_square_side(neighbor)
                
                # Acceptance criterion
                delta = neighbor_score - current_score
                
                if delta < 0 or random.random() < np.exp(-delta / temp):
                    current = neighbor
                    current_score = neighbor_score
                    
                    # Update best
                    if current_score < best_score:
                        best = [copy.deepcopy(tree) for tree in current]
                        best_score = current_score
                
                iteration += 1
                if iteration >= self.max_iterations:
                    break
            
            # Cool down
            temp *= self.cooling_rate
        
        return best
    
    def _generate_neighbor(self, trees: List[ChristmasTree]) -> List[ChristmasTree]:
        """
        Generate a neighbor configuration by perturbing one tree.
        
        Args:
            trees: Current tree configuration
            
        Returns:
            New tree configuration
        """
        neighbor = [copy.deepcopy(tree) for tree in trees]
        
        # Pick random tree to perturb
        idx = random.randint(0, len(neighbor) - 1)
        
        # Choose perturbation type
        perturbation_type = random.choice(['translate', 'rotate', 'both'])
        
        if perturbation_type in ['translate', 'both']:
            # Small translation
            dx = np.random.normal(0, 0.05)
            dy = np.random.normal(0, 0.05)
            neighbor[idx].x += dx
            neighbor[idx].y += dy
        
        if perturbation_type in ['rotate', 'both']:
            # Small rotation
            d_deg = np.random.normal(0, 10)
            neighbor[idx].deg += d_deg
            neighbor[idx].deg = neighbor[idx].deg % 360
        
        neighbor[idx].invalidate_cache()
        
        return neighbor


class LocalSearch:
    """Local search optimizer."""
    
    def __init__(self, 
                 max_iterations: int = 1000,
                 translation_step: float = 0.01,
                 rotation_step: float = 5.0,
                 seed: Optional[int] = None):
        """
        Initialize local search.
        
        Args:
            max_iterations: Maximum iterations
            translation_step: Step size for translation
            rotation_step: Step size for rotation (degrees)
            seed: Random seed
        """
        self.max_iterations = max_iterations
        self.translation_step = translation_step
        self.rotation_step = rotation_step
        
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
    
    def optimize(self, initial_trees: List[ChristmasTree]) -> List[ChristmasTree]:
        """
        Optimize using local search.
        
        Args:
            initial_trees: Initial configuration
            
        Returns:
            Optimized trees
        """
        current = [copy.deepcopy(tree) for tree in initial_trees]
        current_score = calculate_square_side(current)
        
        improved = True
        iteration = 0
        
        while improved and iteration < self.max_iterations:
            improved = False
            
            # Try improving each tree
            for i in range(len(current)):
                # Try small moves
                for dx, dy, d_deg in self._generate_moves():
                    candidate = copy.deepcopy(current[i])
                    candidate.x += dx
                    candidate.y += dy
                    candidate.deg = (candidate.deg + d_deg) % 360
                    candidate.invalidate_cache()
                    
                    # Create new configuration
                    new_config = current[:i] + [candidate] + current[i+1:]
                    
                    # Check collisions
                    if len(check_collisions(new_config)) > 0:
                        continue
                    
                    # Check score
                    new_score = calculate_square_side(new_config)
                    
                    if new_score < current_score:
                        current = new_config
                        current_score = new_score
                        improved = True
                        break
                
                if improved:
                    break
            
            iteration += 1
        
        return current
    
    def _generate_moves(self):
        """Generate candidate moves."""
        step = self.translation_step
        rot_step = self.rotation_step
        
        moves = [
            (step, 0, 0), (-step, 0, 0),
            (0, step, 0), (0, -step, 0),
            (0, 0, rot_step), (0, 0, -rot_step),
            (step, step, 0), (-step, step, 0),
            (step, -step, 0), (-step, -step, 0),
        ]
        
        return moves
