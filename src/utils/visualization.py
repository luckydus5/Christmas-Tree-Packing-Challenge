"""
Visualization utilities for tree packing.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.collections import PatchCollection
import numpy as np
from typing import List, Optional
from ..geometry import ChristmasTree, calculate_bounding_box, calculate_square_side


def plot_trees(trees: List[ChristmasTree], 
               title: Optional[str] = None,
               show_square: bool = True,
               figsize: tuple = (10, 10),
               save_path: Optional[str] = None) -> None:
    """
    Visualize tree packing.
    
    Args:
        trees: List of ChristmasTree instances
        title: Plot title
        show_square: Whether to show bounding square
        figsize: Figure size
        save_path: Path to save figure (if None, displays instead)
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # Plot each tree
    for i, tree in enumerate(trees):
        poly = tree.get_polygon()
        x, y = poly.exterior.xy
        ax.fill(x, y, alpha=0.6, edgecolor='black', linewidth=1)
        
        # Add tree number at center
        centroid = poly.centroid
        ax.text(centroid.x, centroid.y, str(i), 
               ha='center', va='center', fontsize=8)
    
    # Show bounding square
    if show_square and trees:
        min_x, min_y, max_x, max_y = calculate_bounding_box(trees)
        s = calculate_square_side(trees)
        
        # Center the square
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
        
        square = patches.Rectangle(
            (center_x - s/2, center_y - s/2), s, s,
            linewidth=2, edgecolor='red', facecolor='none',
            linestyle='--', label=f'Square (s={s:.3f})'
        )
        ax.add_patch(square)
    
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    
    if title:
        ax.set_title(title, fontsize=14, fontweight='bold')
    else:
        n = len(trees)
        s = calculate_square_side(trees) if trees else 0
        score = (s * s) / n if n > 0 else 0
        ax.set_title(f'{n} Trees - s={s:.3f}, s²/n={score:.3f}', 
                    fontsize=14, fontweight='bold')
    
    ax.legend()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
    else:
        plt.show()


def plot_score_distribution(scores_dict: dict, 
                           title: str = "Score Distribution by n",
                           save_path: Optional[str] = None) -> None:
    """
    Plot score distribution across different n values.
    
    Args:
        scores_dict: Dictionary mapping n -> score metrics
        title: Plot title
        save_path: Path to save figure
    """
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    
    ns = sorted(scores_dict.keys())
    s_values = [scores_dict[n]['s'] for n in ns]
    s2_over_n = [scores_dict[n]['s2_over_n'] for n in ns]
    
    # Plot s values
    axes[0].plot(ns, s_values, marker='o', markersize=3, linewidth=1)
    axes[0].set_xlabel('Number of trees (n)')
    axes[0].set_ylabel('Square side (s)')
    axes[0].set_title('Square Side vs Number of Trees')
    axes[0].grid(True, alpha=0.3)
    
    # Plot normalized scores
    axes[1].plot(ns, s2_over_n, marker='o', markersize=3, linewidth=1, color='orange')
    axes[1].set_xlabel('Number of trees (n)')
    axes[1].set_ylabel('Normalized score (s²/n)')
    axes[1].set_title('Normalized Score vs Number of Trees')
    axes[1].grid(True, alpha=0.3)
    
    plt.suptitle(title, fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
    else:
        plt.show()


def plot_worst_cases(scores_dict: dict, 
                     top_k: int = 10,
                     title: str = "Worst Scoring Puzzles",
                     save_path: Optional[str] = None) -> None:
    """
    Plot the worst scoring puzzles.
    
    Args:
        scores_dict: Dictionary mapping n -> score metrics
        top_k: Number of worst cases to show
        title: Plot title
        save_path: Path to save figure
    """
    # Sort by s2/n descending
    sorted_items = sorted(
        [(n, data['s2_over_n']) for n, data in scores_dict.items()],
        key=lambda x: x[1],
        reverse=True
    )[:top_k]
    
    ns = [item[0] for item in sorted_items]
    scores = [item[1] for item in sorted_items]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars = ax.barh(range(len(ns)), scores, color='coral')
    ax.set_yticks(range(len(ns)))
    ax.set_yticklabels([f'n={n}' for n in ns])
    ax.set_xlabel('Normalized score (s²/n)')
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (n, score) in enumerate(zip(ns, scores)):
        ax.text(score, i, f' {score:.3f}', va='center')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
    else:
        plt.show()
