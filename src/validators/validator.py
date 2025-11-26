"""
Submission validation and metric calculation.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from ..geometry import ChristmasTree, check_collisions, calculate_square_side


class SubmissionValidator:
    """Validates submissions according to competition rules."""
    
    MAX_COORDINATE = 100.0  # Competition constraint
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate_format(self, df: pd.DataFrame) -> bool:
        """
        Validate the format of a submission dataframe.
        
        Args:
            df: Submission dataframe with columns [id, x, y, deg]
            
        Returns:
            True if format is valid, False otherwise
        """
        self.errors = []
        self.warnings = []
        
        # Check required columns
        required_cols = ['id', 'x', 'y', 'deg']
        if not all(col in df.columns for col in required_cols):
            self.errors.append(f"Missing required columns. Expected: {required_cols}")
            return False
        
        # Check id format (nnn_i where nnn is tree count, i is index)
        id_pattern = r'^\d{3}_\d+$'
        invalid_ids = df[~df['id'].str.match(id_pattern)]
        if len(invalid_ids) > 0:
            self.errors.append(f"Invalid id format. Example invalid: {invalid_ids['id'].iloc[0]}")
            return False
        
        # Check that all values are strings starting with 's'
        for col in ['x', 'y', 'deg']:
            if not all(df[col].astype(str).str.startswith('s')):
                self.errors.append(f"Column '{col}' values must be strings starting with 's'")
                return False
        
        # Check completeness (1-200 trees)
        tree_counts = df['id'].str.split('_').str[0].astype(int).unique()
        expected_counts = set(range(1, 201))
        missing = expected_counts - set(tree_counts)
        if missing:
            self.errors.append(f"Missing tree counts: {sorted(list(missing))[:10]}...")
            return False
        
        return True
    
    def validate_coordinates(self, df: pd.DataFrame) -> bool:
        """
        Validate that coordinates are within allowed range.
        
        Args:
            df: Submission dataframe
            
        Returns:
            True if coordinates are valid, False otherwise
        """
        # Parse numeric values
        x_vals = df['x'].str[1:].astype(float)
        y_vals = df['y'].str[1:].astype(float)
        
        # Check coordinate bounds
        max_x = max(abs(x_vals.min()), abs(x_vals.max()))
        max_y = max(abs(y_vals.min()), abs(y_vals.max()))
        
        if max_x > self.MAX_COORDINATE or max_y > self.MAX_COORDINATE:
            self.errors.append(
                f"Coordinates exceed limit of ±{self.MAX_COORDINATE}. "
                f"Max |x|={max_x:.2f}, Max |y|={max_y:.2f}"
            )
            return False
        
        return True
    
    def validate_collisions(self, df: pd.DataFrame, verbose: bool = False) -> bool:
        """
        Validate that no trees overlap (collision check).
        
        Args:
            df: Submission dataframe
            verbose: If True, print collision details
            
        Returns:
            True if no collisions, False otherwise
        """
        # Group by tree count
        df['n_trees'] = df['id'].str.split('_').str[0].astype(int)
        
        has_collisions = False
        
        for n in range(1, 201):
            puzzle_df = df[df['n_trees'] == n].copy()
            if len(puzzle_df) == 0:
                continue
            
            # Parse positions
            trees = []
            for _, row in puzzle_df.iterrows():
                x = float(row['x'][1:])
                y = float(row['y'][1:])
                deg = float(row['deg'][1:])
                trees.append(ChristmasTree(x, y, deg))
            
            # Check collisions
            collisions = check_collisions(trees)
            if collisions:
                has_collisions = True
                self.errors.append(f"Collisions detected in {n}-tree puzzle: {len(collisions)} pairs")
                if verbose:
                    for i, j in collisions[:5]:  # Show first 5
                        print(f"  Trees {i} and {j} collide in {n}-tree puzzle")
        
        return not has_collisions
    
    def validate_submission(self, df: pd.DataFrame, 
                          check_collisions: bool = True,
                          verbose: bool = False) -> bool:
        """
        Run all validation checks on a submission.
        
        Args:
            df: Submission dataframe
            check_collisions: Whether to check for tree overlaps (slow)
            verbose: Print detailed information
            
        Returns:
            True if all validations pass, False otherwise
        """
        if not self.validate_format(df):
            return False
        
        if not self.validate_coordinates(df):
            return False
        
        if check_collisions and not self.validate_collisions(df, verbose):
            return False
        
        return True
    
    def get_errors(self) -> List[str]:
        """Get list of validation errors."""
        return self.errors
    
    def get_warnings(self) -> List[str]:
        """Get list of validation warnings."""
        return self.warnings


class MetricCalculator:
    """Calculate competition metric."""
    
    @staticmethod
    def calculate_score(df: pd.DataFrame) -> float:
        """
        Calculate the competition score: sum of (s^2 / n) for each puzzle.
        
        Args:
            df: Submission dataframe
            
        Returns:
            Total score (lower is better)
        """
        df = df.copy()
        df['n_trees'] = df['id'].str.split('_').str[0].astype(int)
        
        total_score = 0.0
        
        for n in range(1, 201):
            puzzle_df = df[df['n_trees'] == n]
            if len(puzzle_df) == 0:
                continue
            
            # Parse positions
            trees = []
            for _, row in puzzle_df.iterrows():
                x = float(row['x'][1:])
                y = float(row['y'][1:])
                deg = float(row['deg'][1:])
                trees.append(ChristmasTree(x, y, deg))
            
            # Calculate square side
            s = calculate_square_side(trees)
            
            # Add to score
            score = (s * s) / n
            total_score += score
        
        return total_score
    
    @staticmethod
    def calculate_per_n_scores(df: pd.DataFrame) -> Dict[int, Dict[str, float]]:
        """
        Calculate detailed metrics for each n-tree puzzle.
        
        Args:
            df: Submission dataframe
            
        Returns:
            Dictionary mapping n -> {s, s2_over_n, area}
        """
        df = df.copy()
        df['n_trees'] = df['id'].str.split('_').str[0].astype(int)
        
        results = {}
        
        for n in range(1, 201):
            puzzle_df = df[df['n_trees'] == n]
            if len(puzzle_df) == 0:
                continue
            
            # Parse positions
            trees = []
            for _, row in puzzle_df.iterrows():
                x = float(row['x'][1:])
                y = float(row['y'][1:])
                deg = float(row['deg'][1:])
                trees.append(ChristmasTree(x, y, deg))
            
            # Calculate metrics
            s = calculate_square_side(trees)
            
            results[n] = {
                's': s,
                's2_over_n': (s * s) / n,
                'area': s * s,
            }
        
        return results
    
    @staticmethod
    def find_worst_puzzles(df: pd.DataFrame, top_k: int = 10) -> List[Tuple[int, float]]:
        """
        Find the puzzles with worst (highest) normalized area.
        
        Args:
            df: Submission dataframe
            top_k: Number of worst puzzles to return
            
        Returns:
            List of (n, s2_over_n) tuples, sorted by score descending
        """
        scores = MetricCalculator.calculate_per_n_scores(df)
        
        # Sort by s2/n descending
        sorted_scores = sorted(
            [(n, data['s2_over_n']) for n, data in scores.items()],
            key=lambda x: x[1],
            reverse=True
        )
        
        return sorted_scores[:top_k]
