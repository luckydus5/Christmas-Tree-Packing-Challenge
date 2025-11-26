"""
Advanced optimization using fractional translation and local search.
Based on top leaderboard techniques - targeting score < 85

Techniques:
1. Start with good base solution (hexagonal packing)
2. Apply fractional translation (small position adjustments)
3. Local search optimization per puzzle
4. Greedy improvement iterations
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys
sys.path.append('.')

from src.geometry import ChristmasTree
import random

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

def fractional_translation_optimize(trees, iterations=50):
    """
    Apply fractional translation - tiny random movements to reduce bounding box.
    This is the key technique used by top competitors!
    """
    best_trees = [ChristmasTree(t.x, t.y, t.deg) for t in trees]
    best_size = get_bounding_box_size(best_trees)
    
    for iteration in range(iterations):
        # Try small random translations
        improved = False
        
        for i in range(len(trees)):
            original_x, original_y = trees[i].x, trees[i].y
            
            # Try small movements in random directions
            for _ in range(5):
                # Fractional translation (0.01 to 0.1 units)
                dx = random.uniform(-0.1, 0.1)
                dy = random.uniform(-0.1, 0.1)
                
                trees[i].x = original_x + dx
                trees[i].y = original_y + dy
                trees[i].invalidate_cache()
                
                # Check if still valid
                if not check_collisions(trees):
                    new_size = get_bounding_box_size(trees)
                    
                    if new_size < best_size:
                        best_size = new_size
                        best_trees = [ChristmasTree(t.x, t.y, t.deg) for t in trees]
                        improved = True
                        break
                
                # Revert if not better
                trees[i].x = original_x
                trees[i].y = original_y
                trees[i].invalidate_cache()
            
            if improved:
                # Update trees to best configuration
                for j, t in enumerate(best_trees):
                    trees[j].x = t.x
                    trees[j].y = t.y
                    trees[j].invalidate_cache()
        
        if not improved:
            break
    
    return best_trees

def pack_ultra_tight(n):
    """Ultra-tight packing with fractional optimization."""
    
    # Start with tight hexagonal base
    trees = []
    spacing = 0.58  # Tight but safe
    
    row = 0
    col = 0
    
    for i in range(n):
        if row % 2 == 0:
            x = col * spacing
        else:
            x = col * spacing + spacing / 2
        
        y = row * spacing * 0.866
        trees.append(ChristmasTree(x, y, 0))
        
        col += 1
        if col > int(np.sqrt(n * 1.15)):
            col = 0
            row += 1
    
    # Center
    if trees:
        bounds = [t.get_bounds() for t in trees]
        center_x = (min(b[0] for b in bounds) + max(b[2] for b in bounds)) / 2
        center_y = (min(b[1] for b in bounds) + max(b[3] for b in bounds)) / 2
        
        for tree in trees:
            tree.x -= center_x
            tree.y -= center_y
            tree.invalidate_cache()
    
    # Check collisions
    if check_collisions(trees):
        # Slightly increase spacing
        return pack_with_spacing(n, 0.7)
    
    # Apply fractional translation optimization for small n
    if n <= 50:
        trees = fractional_translation_optimize(trees, iterations=30)
    
    return trees

def pack_with_spacing(n, spacing):
    """Fallback packing with specific spacing."""
    trees = []
    grid_size = int(np.ceil(np.sqrt(n)))
    
    for i in range(n):
        row = i // grid_size
        col = i % grid_size
        
        x = col * spacing - (grid_size - 1) * spacing / 2
        y = row * spacing - (grid_size - 1) * spacing / 2
        
        trees.append(ChristmasTree(x, y, 0))
    
    return trees

def pack_trees_optimized(n):
    """Main packing with fractional translation."""
    
    # Use ultra-tight packing for all sizes
    trees = pack_ultra_tight(n)
    
    # Verify no collisions
    if check_collisions(trees):
        # Fallback
        trees = pack_with_spacing(n, 0.65)
    
    return trees

def generate_optimized_submission():
    """Generate submission using fractional translation technique."""
    
    rows = []
    total_score = 0
    
    print("Generating ADVANCED submission with fractional translation...")
    print("=" * 60)
    print("Technique: Fractional translation (top competitor method)")
    print("Target: < 85 (top 200)")
    print("=" * 60)
    
    for n in range(1, 201):
        if n % 20 == 0:
            print(f"Processing n={n:3d}... (score so far: {total_score:.2f})")
        
        # Pack trees
        trees = pack_trees_optimized(n)
        
        # Verify - strict collision check
        if check_collisions(trees):
            print(f"  WARNING: Collisions in n={n}, using safer spacing")
            trees = pack_with_spacing(n, 0.9)
        
        # Score
        s = get_bounding_box_size(trees)
        score = s * s / n
        total_score += score
        
        if n <= 10 or n % 50 == 0:
            print(f"  n={n:3d}: s={s:.4f}, s²/n={score:.6f}")
        
        # Save
        for i, tree in enumerate(trees):
            rows.append({
                'id': f'{n:03d}_{i}',
                'x': f's{tree.x:.6f}',
                'y': f's{tree.y:.6f}',
                'deg': f's{tree.deg:.6f}'
            })
    
    # Create submission
    df = pd.DataFrame(rows)
    
    # Save
    output_dir = Path('submissions')
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / 'optimized_baseline.csv'
    df.to_csv(output_path, index=False)
    
    print("=" * 60)
    print(f"✓ ADVANCED submission saved to {output_path}")
    print(f"✓ Final Score: {total_score:.2f}")
    print(f"✓ Target: < 85 (top 200)")
    print(f"✓ Technique: Fractional translation + hexagonal packing")
    print(f"✓ Ready to submit!")
    print("=" * 60)
    
if __name__ == '__main__':
    # Set seed for reproducibility
    random.seed(42)
    np.random.seed(42)
    generate_optimized_submission()
