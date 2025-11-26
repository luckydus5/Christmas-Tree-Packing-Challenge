"""
Submission I/O utilities for reading and writing CSV files.
"""

import pandas as pd
from typing import List, Dict
from ..geometry import ChristmasTree


class SubmissionIO:
    """Handle reading and writing submission files."""
    
    PREFIX = 's'
    
    @staticmethod
    def format_value(value: float, precision: int = 6) -> str:
        """
        Format a numeric value with 's' prefix.
        
        Args:
            value: Numeric value
            precision: Decimal precision
            
        Returns:
            String formatted as 's{value}'
        """
        return f"{SubmissionIO.PREFIX}{value:.{precision}f}"
    
    @staticmethod
    def parse_value(s: str) -> float:
        """
        Parse a value with 's' prefix.
        
        Args:
            s: String starting with 's'
            
        Returns:
            Numeric value
        """
        if isinstance(s, str) and s.startswith(SubmissionIO.PREFIX):
            return float(s[1:])
        return float(s)
    
    @staticmethod
    def read_submission(filepath: str) -> pd.DataFrame:
        """
        Read a submission CSV file.
        
        Args:
            filepath: Path to CSV file
            
        Returns:
            DataFrame with columns [id, x, y, deg]
        """
        df = pd.read_csv(filepath)
        return df
    
    @staticmethod
    def write_submission(filepath: str, trees_dict: Dict[int, List[ChristmasTree]], 
                        precision: int = 6) -> None:
        """
        Write trees to submission CSV file.
        
        Args:
            filepath: Output file path
            trees_dict: Dictionary mapping n -> list of trees
            precision: Decimal precision for coordinates
        """
        rows = []
        
        for n in sorted(trees_dict.keys()):
            trees = trees_dict[n]
            for i, tree in enumerate(trees):
                row = {
                    'id': f"{n:03d}_{i}",
                    'x': SubmissionIO.format_value(tree.x, precision),
                    'y': SubmissionIO.format_value(tree.y, precision),
                    'deg': SubmissionIO.format_value(tree.deg, precision),
                }
                rows.append(row)
        
        df = pd.DataFrame(rows)
        df.to_csv(filepath, index=False)
    
    @staticmethod
    def trees_from_submission(df: pd.DataFrame, n: int) -> List[ChristmasTree]:
        """
        Extract trees for a specific n from submission dataframe.
        
        Args:
            df: Submission dataframe
            n: Number of trees
            
        Returns:
            List of ChristmasTree instances
        """
        # Filter for this n
        puzzle_df = df[df['id'].str.startswith(f"{n:03d}_")].copy()
        puzzle_df = puzzle_df.sort_values(by='id')
        
        trees = []
        for _, row in puzzle_df.iterrows():
            x = SubmissionIO.parse_value(row['x'])
            y = SubmissionIO.parse_value(row['y'])
            deg = SubmissionIO.parse_value(row['deg'])
            trees.append(ChristmasTree(x, y, deg))
        
        return trees
    
    @staticmethod
    def create_empty_submission() -> pd.DataFrame:
        """
        Create an empty submission dataframe with correct structure.
        
        Returns:
            Empty DataFrame with columns [id, x, y, deg]
        """
        return pd.DataFrame(columns=['id', 'x', 'y', 'deg'])
