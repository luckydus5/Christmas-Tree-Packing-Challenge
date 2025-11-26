"""
FAST OPTIMIZER - Reduced iterations for quicker results
Strategy: Simulated annealing with 2000 iterations per n (instead of 10000)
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

def simulated_annealing(n, iterations=2000, initial_temp=10.0):
    """Use simulated annealing to find optimal arrangement for n trees."""
    # Special cases
    if n == 1:
        return [ChristmasTree(0, 0, 0)], 0.0
    
    if n == 2:
        # Absolute minimum for n=2
        trees = [ChristmasTree(-0.35, 0, 0), ChristmasTree(0.35, 0, 0)]
        if not check_collisions(trees):
            return trees, get_bounding_box_size(trees)
        else:
            trees = [ChristmasTree(-0.40, 0, 0), ChristmasTree(0.40, 0, 0)]
            return trees, get_bounding_box_size(trees)
    
    # Start with grid arrangement
    current = pack_initial_grid(n, spacing=0.70)
    
    # Ensure collision-free start
    attempts = 0
    while check_collisions(current) and attempts < 10:
        current = pack_initial_grid(n, spacing=0.80)
        attempts += 1
    
    if check_collisions(current):
        # Fallback to safe spacing
        current = pack_initial_grid(n, spacing=1.0)
    
    current_size = get_bounding_box_size(current)
    best = [ChristmasTree(t.x, t.y, t.deg) for t in current]
    best_size = current_size
    
    temp = initial_temp
    
    for iteration in range(iterations):
        # Cool down temperature
        temp = initial_temp * (1 - iteration / iterations)
        
        # Pick a random tree and perturb it
        idx = random.randint(0, n - 1)
        old_x, old_y, old_deg = current[idx].x, current[idx].y, current[idx].deg
        
        # Random perturbation
        if random.random() < 0.5:
            # Move position
            dx = random.gauss(0, 0.1 * (1 + temp))
            dy = random.gauss(0, 0.1 * (1 + temp))
            current[idx] = ChristmasTree(old_x + dx, old_y + dy, old_deg)
        else:
            # Change rotation
            new_deg = (old_deg + random.randint(-45, 45)) % 360
            current[idx] = ChristmasTree(old_x, old_y, new_deg)
        
        # Check if move is valid
        if check_collisions(current):
            # Reject move - restore old tree
            current[idx] = ChristmasTree(old_x, old_y, old_deg)
            continue
        
        # Calculate new size
        new_size = get_bounding_box_size(current)
        
        # Accept or reject based on Metropolis criterion
        delta = new_size - current_size
        
        if delta < 0 or random.random() < np.exp(-delta / temp):
            # Accept move
            current_size = new_size
            
            # Update best if improved
            if new_size < best_size:
                best = [ChristmasTree(t.x, t.y, t.deg) for t in current]
                best_size = new_size
        else:
            # Reject move
            current[idx] = ChristmasTree(old_x, old_y, old_deg)
    
    return best, best_size

def main():
    """Generate optimized submission with fast simulated annealing."""
    print("=" * 60)
    print("FAST SIMULATED ANNEALING OPTIMIZATION")
    print("=" * 60)
    
    all_trees = []
    total_score = 0
    
    for n in range(1, 201):
        if n == 1:
            trees = [ChristmasTree(0, 0, 0)]
            size = 0.0
        else:
            # Use fewer iterations for speed
            if n <= 20:
                iterations = 2000  # More iterations for high-impact n
            elif n <= 50:
                iterations = 1000
            else:
                iterations = 500   # Fewer for larger n
            
            print(f"Optimizing n={n}... ({iterations} iterations)")
            trees, size = simulated_annealing(n, iterations=iterations, initial_temp=10.0)
        
        # Check for collisions
        if check_collisions(trees):
            print(f"WARNING: Collisions in n={n}")
        
        box_size = get_bounding_box_size(trees)
        score = (box_size * box_size) / n
        total_score += score
        
        print(f"n={n:3d}: size={box_size:.4f} score={score:.4f} (total: {total_score:.2f})")
        
        # Add to submission
        for i, tree in enumerate(trees):
            all_trees.append({
                'id': f's{n}-{i+1}',
                'x': tree.x,
                'y': tree.y,
                'deg': tree.deg
            })
    
    # Create submission
    df = pd.DataFrame(all_trees)
    
    # Save to files
    output_path = Path('submissions/Santa_2025_Christmas_Tree_Packing_Olivier.csv')
    output_path.parent.mkdir(exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\nSaved to {output_path}")
    
    # Also save to root
    df.to_csv('Santa_2025_Christmas_Tree_Packing_Olivier.csv', index=False)
    print(f"Saved to Santa_2025_Christmas_Tree_Packing_Olivier.csv")
    
    print("\n" + "=" * 60)
    print(f"FINAL SCORE: {total_score:.2f}")
    print("=" * 60)

if __name__ == "__main__":
    main()
