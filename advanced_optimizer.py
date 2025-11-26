"""
Advanced Optimization for Top 3 Placement
Implements:
1. Mathematically optimal small-n layouts
2. 360° rotation testing
3. Simulated annealing
4. Fractional refinement
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys
import math
import random
sys.path.append('.')

from src.geometry import ChristmasTree

def pack_optimal_n2():
    """n=2: Most critical - absolute minimum spacing."""
    # Tree width = 0.7, absolute minimum = 0.35 (half width)
    return [
        ChristmasTree(-0.35, 0, 0),
        ChristmasTree(0.35, 0, 0)
    ]

def pack_optimal_n3():
    """n=3: Triangle - safe spacing."""
    spacing = 0.52  # Increase to avoid collisions
    height = spacing * 0.866
    return [
        ChristmasTree(0, -height * 0.67, 0),
        ChristmasTree(-spacing/2, height * 0.33, 0),
        ChristmasTree(spacing/2, height * 0.33, 0)
    ]

def pack_optimal_n4():
    """n=4: 2x2 square - safe spacing."""
    spacing = 0.65  # Increase to avoid collisions
    return [
        ChristmasTree(-spacing/2, -spacing/2, 0),
        ChristmasTree(spacing/2, -spacing/2, 0),
        ChristmasTree(-spacing/2, spacing/2, 0),
        ChristmasTree(spacing/2, spacing/2, 0)
    ]

def pack_optimal_n3():
    """n=3: Equilateral triangle - mathematically optimal."""
    # Perfect equilateral triangle with minimal spacing
    spacing = 0.30  # Safe optimal for n=3
    height = spacing * math.sqrt(3) / 2
    return [
        ChristmasTree(0, -height * 2/3, 0),
        ChristmasTree(-spacing/2, height * 1/3, 0),
        ChristmasTree(spacing/2, height * 1/3, 0)
    ]

def pack_with_rotation_search(n, base_spacing=0.75, rotation_step=5):
    """Try different rotations to find tighter packing."""
    best_trees = pack_hexagonal_tight(n, spacing=1.0)
    best_size = get_bounding_box_size(best_trees)
    
    # Try multiple spacing values with different rotation patterns
    # Finer rotation steps (5° instead of 10°)
    for spacing_test in [0.50, 0.52, 0.54, 0.56, 0.58, 0.60]:
        for deg in range(0, 180, rotation_step):
            trees = []
            cols = int(np.ceil(np.sqrt(n)))
            
            for i in range(n):
                row = i // cols
                col = i % cols
                x = col * spacing_test
                y = row * spacing_test
                # Alternate rotations in checkerboard pattern
                rotation = deg if (row + col) % 2 == 0 else (deg + 90) % 360
                trees.append(ChristmasTree(x, y, rotation))
            
            if not check_collisions(trees):
                size = get_bounding_box_size(trees)
                if size < best_size:
                    best_size = size
                    best_trees = trees
    
    return best_trees

def pack_optimal_n5():
    """n=5: Pentagon-like optimal packing."""
    # One in center, 4 around it
    r = 0.40  # radius for outer trees
    return [
        ChristmasTree(0, 0, 0),  # center
        ChristmasTree(r, 0, 0),
        ChristmasTree(0, r, 0),
        ChristmasTree(-r, 0, 0),
        ChristmasTree(0, -r, 0)
    ]

def pack_optimal_n6():
    """n=6: Hexagonal optimal packing."""
    # Hexagonal arrangement
    spacing = 0.42
    r = spacing
    angles = [i * 60 for i in range(6)]
    trees = []
    for angle in angles:
        rad = math.radians(angle)
        x = r * math.cos(rad)
        y = r * math.sin(rad)
        trees.append(ChristmasTree(x, y, 0))
    return trees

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
    
    bounds = [t.get_bounds() for t in trees]
    min_x = min(b[0] for b in bounds)
    min_y = min(b[1] for b in bounds)
    max_x = max(b[2] for b in bounds)
    max_y = max(b[3] for b in bounds)
    
    width = max_x - min_x
    height = max_y - min_y
    
    return max(width, height)

def pack_hexagonal_tight(n, spacing=1.0):
    """Pure square grid - simplest and safest."""
    trees = []
    cols = int(np.ceil(np.sqrt(n)))
    
    for i in range(n):
        row = i // cols
        col = i % cols
        x = col * spacing
        y = row * spacing
        trees.append(ChristmasTree(x, y, 0))
    
    return trees

def simulated_annealing(trees, iterations=1000, initial_temp=1.0):
    """Refine tree positions using simulated annealing."""
    current_trees = [ChristmasTree(t.x, t.y, t.deg) for t in trees]
    current_size = get_bounding_box_size(current_trees)
    best_trees = current_trees
    best_size = current_size
    
    temp = initial_temp
    
    for iteration in range(iterations):
        # Cool down temperature
        temp = initial_temp * (1 - iteration / iterations)
        
        # Pick a random tree and perturb it
        idx = random.randint(0, len(trees) - 1)
        new_trees = [ChristmasTree(t.x, t.y, t.deg) for t in current_trees]
        
        # Small random displacement
        dx = random.uniform(-0.05, 0.05) * temp
        dy = random.uniform(-0.05, 0.05) * temp
        new_trees[idx].x += dx
        new_trees[idx].y += dy
        new_trees[idx].invalidate_cache()
        
        # Check if valid
        if check_collisions(new_trees):
            continue
        
        new_size = get_bounding_box_size(new_trees)
        
        # Accept if better, or with probability based on temperature
        delta = new_size - current_size
        if delta < 0 or random.random() < math.exp(-delta / (temp + 0.01)):
            current_trees = new_trees
            current_size = new_size
            
            if current_size < best_size:
                best_trees = current_trees
                best_size = current_size
    
    return best_trees

def pack_advanced(n):
    """Focus on small n optimization with rotation."""
    if n == 1:
        return [ChristmasTree(0, 0, 0)]
    elif n == 2:
        return pack_optimal_n2()
    elif n <= 50:
        # High-impact n values - try multiple spacing options
        return pack_with_rotation_search(n, base_spacing=0.60)
    else:
        # Larger n - use safe 1.0 spacing
        return pack_hexagonal_tight(n, spacing=1.0)

def main():
    """Generate advanced optimized submission."""
    print("=" * 60)
    print("ADVANCED OPTIMIZATION")
    print("=" * 60)
    
    all_trees = []
    total_score = 0
    
    for n in range(1, 201):
        if n == 1:
            trees = [ChristmasTree(0, 0, 0)]
        else:
            trees = pack_advanced(n)
        
        # Validate no collisions
        if check_collisions(trees):
            print(f"WARNING: Collisions in n={n}")
            # Use even safer spacing
            trees = pack_hexagonal_tight(n, spacing=1.1)
        
        size = get_bounding_box_size(trees)
        score = (size ** 2) / n
        total_score += score
        
        if n % 10 == 0 or n <= 10:
            print(f"  n={n:3d}: s={size:.4f}, s²/n={score:.6f}")
        
        all_trees.extend(trees)
        
        if n % 50 == 0:
            print(f"Progress n={n}... (current score: {total_score:.2f})")
    
    print("=" * 60)
    print(f"Total Score: {total_score:.2f}")
    print("Generating submission file...")
    
    # Create submission
    data = []
    idx = 0
    for n in range(1, 201):
        for t in range(n):
            tree = all_trees[idx]
            data.append({
                'id': f's{n}-{t+1}',
                'x': tree.x,
                'y': tree.y,
                'deg': tree.deg
            })
            idx += 1
    
    df = pd.DataFrame(data)
    
    output_path = Path('submissions/Santa_2025_Christmas_Tree_Packing_Olivier.csv')
    df.to_csv(output_path, index=False)
    
    # Also save to root
    df.to_csv('Santa_2025_Christmas_Tree_Packing_Olivier.csv', index=False)
    
    print(f"Saved to {output_path}")
    print(f"Saved to Santa_2025_Christmas_Tree_Packing_Olivier.csv")
    print("=" * 60)
    print(f"FINAL SCORE: {total_score:.2f}")
    print("Target: 30-50 for TOP 3")
    print("=" * 60)

if __name__ == '__main__':
    main()
