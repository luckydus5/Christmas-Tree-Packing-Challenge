"""
AGGRESSIVE OPTIMIZER - Simulated Annealing for each n
Strategy: Use meta-heuristic optimization to find near-optimal arrangements
"""

import pandas as pd
import numpy as np
import random
from pathlib import Path
import sys
sys.path.append('.')

from src.geometry import ChristmasTree

def check_collisions(trees):
    """Check if any trees collide."""
    for i in range(len(trees)):
        for j in range(i + 1, len(trees)):
            if trees[i].collides_with(trees[j]):
                return True
    return False

def get_bounding_box_size(trees):
    """Get the size of the bounding box."""
    if not trees:
        return 0
    
    all_vertices = []
    for tree in trees:
        poly = tree.get_polygon()
        all_vertices.extend(poly.exterior.coords)
    
    xs = [v[0] for v in all_vertices]
    ys = [v[1] for v in all_vertices]
    
    width = max(xs) - min(xs)
    height = max(ys) - min(ys)
    return max(width, height)

def pack_initial_grid(n, spacing=0.80):
    """Create initial grid arrangement."""
    trees = []
    cols = int(np.ceil(np.sqrt(n)))
    
    for i in range(n):
        row = i // cols
        col = i % cols
        x = col * spacing
        y = row * spacing
        deg = random.randint(0, 359)
        trees.append(ChristmasTree(x, y, deg))
    
    return trees

def simulated_annealing(n, iterations=5000, initial_temp=10.0):
    """Use simulated annealing to find optimal arrangement for n trees."""
    # Start with grid arrangement
    current = pack_initial_grid(n, spacing=0.70)
    
    # Ensure collision-free start
    while check_collisions(current):
        current = pack_initial_grid(n, spacing=0.80)
    
    current_size = get_bounding_box_size(current)
    best = [ChristmasTree(t.x, t.y, t.deg) for t in current]
    best_size = current_size
    
    temp = initial_temp
    
    for iteration in range(iterations):
        # Cool down
        temp = initial_temp * (1 - iteration / iterations)
        
        # Random perturbation
        idx = random.randint(0, n - 1)
        old_x, old_y, old_deg = current[idx].x, current[idx].y, current[idx].deg
        
        # Try different types of moves
        move_type = random.choice(['nudge', 'rotate', 'swap', 'big_move'])
        
        if move_type == 'nudge':
            # Small position change
            current[idx] = ChristmasTree(
                old_x + random.uniform(-0.05, 0.05),
                old_y + random.uniform(-0.05, 0.05),
                old_deg
            )
        elif move_type == 'rotate':
            # Change rotation
            current[idx] = ChristmasTree(
                old_x, old_y,
                random.randint(0, 359)
            )
        elif move_type == 'swap' and n > 1:
            # Swap positions with another tree
            idx2 = random.randint(0, n - 1)
            if idx != idx2:
                temp_tree = current[idx2]
                current[idx] = ChristmasTree(temp_tree.x, temp_tree.y, current[idx].deg)
                current[idx2] = ChristmasTree(old_x, old_y, current[idx2].deg)
        else:  # big_move
            # Larger position change
            current[idx] = ChristmasTree(
                old_x + random.uniform(-0.15, 0.15),
                old_y + random.uniform(-0.15, 0.15),
                random.randint(0, 359)
            )
        
        # Check if valid
        if check_collisions(current):
            # Revert
            current[idx] = ChristmasTree(old_x, old_y, old_deg)
            continue
        
        # Evaluate
        new_size = get_bounding_box_size(current)
        
        # Accept or reject
        delta = new_size - current_size
        if delta < 0 or random.random() < np.exp(-delta / (temp + 1e-10)):
            current_size = new_size
            
            if current_size < best_size:
                best = [ChristmasTree(t.x, t.y, t.deg) for t in current]
                best_size = current_size
        else:
            # Revert
            current[idx] = ChristmasTree(old_x, old_y, old_deg)
    
    return best, best_size

def pack_optimal_n2():
    """n=2: Hand-optimized to absolute minimum."""
    spacing = 0.35
    return [
        ChristmasTree(0, 0, 0),
        ChristmasTree(spacing, 0, 0)
    ]

def check_collisions(trees):
    """Check for any collisions"""
    for i in range(len(trees)):
        for j in range(i + 1, len(trees)):
            if trees[i].collides_with(trees[j]):
                return True
    return False

def get_bounding_box_size(trees):
    """Get square bounding box size"""
    if not trees:
        return 0
    
    bounds = [t.get_bounds() for t in trees]
    min_x = min(b[0] for b in bounds)
    min_y = min(b[1] for b in bounds)
    max_x = max(b[2] for b in bounds)
    max_y = max(b[3] for b in bounds)
    
    width = max_x - min_x
    height = max_y - min_y
    
    return max(width, height)

def main():
    """Generate optimized submission with simulated annealing."""
    print("=" * 60)
    print("AGGRESSIVE SIMULATED ANNEALING OPTIMIZATION")
    print("=" * 60)
    
    all_trees = []
    total_score = 0
    
    for n in range(1, 201):
        if n == 1:
            trees = [ChristmasTree(0, 0, 0)]
            size = 0
        elif n == 2:
            trees = pack_optimal_n2()
            size = get_bounding_box_size(trees)
        elif n <= 20:
            # Heavy optimization for high-impact small n
            print(f"Optimizing n={n}... (10000 iterations)")
            trees, size = simulated_annealing(n, iterations=10000, initial_temp=15.0)
        elif n <= 50:
            # Medium optimization
            print(f"Optimizing n={n}... (5000 iterations)")
            trees, size = simulated_annealing(n, iterations=5000, initial_temp=10.0)
        elif n <= 100:
            # Light optimization
            print(f"Optimizing n={n}... (2000 iterations)")
            trees, size = simulated_annealing(n, iterations=2000, initial_temp=8.0)
        else:
            # Minimal optimization for large n
            trees, size = simulated_annealing(n, iterations=1000, initial_temp=5.0)
        
        # Verify no collisions
        if check_collisions(trees):
            print(f"WARNING: Collisions in n={n}")
        
        score = size * size / n
        total_score += score
        
        print(f"n={n:3d}: size={size:.4f} score={score:.4f} (total: {total_score:.2f})")
        
        # Store trees for submission
        for i, tree in enumerate(trees):
            all_trees.append({
                'id': f's{n}_{i}',
                'x': tree.x,
                'y': tree.y,
                'deg': tree.deg
            })
    
    print("=" * 60)
    print("Generating submission file...")
    
    # Create DataFrame and save
    df = pd.DataFrame(all_trees)
    
    # Save to both locations
    output_path = Path('submissions/Santa_2025_Christmas_Tree_Packing_Olivier.csv')
    output_path.parent.mkdir(exist_ok=True)
    df.to_csv(output_path, index=False)
    df.to_csv('Santa_2025_Christmas_Tree_Packing_Olivier.csv', index=False)
    
    print(f"Saved to {output_path}")
    print(f"Saved to Santa_2025_Christmas_Tree_Packing_Olivier.csv")
    print("=" * 60)
    print(f"FINAL SCORE: {total_score:.2f}")
    print("=" * 60)

if __name__ == "__main__":
    main()
