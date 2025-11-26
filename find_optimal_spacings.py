"""Find optimal spacing for each n value through systematic search."""
import numpy as np
from src.geometry.tree import ChristmasTree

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

def pack_grid(n, spacing):
    """Pack n trees in grid with given spacing."""
    trees = []
    cols = int(np.ceil(np.sqrt(n)))
    
    for i in range(n):
        row = i // cols
        col = i % cols
        x = col * spacing
        y = row * spacing
        trees.append(ChristmasTree(x, y, 0))
    
    return trees

def pack_grid_rotated(n, spacing, rotation=30):
    """Pack n trees in grid with rotation."""
    trees = []
    cols = int(np.ceil(np.sqrt(n)))
    
    for i in range(n):
        row = i // cols
        col = i % cols
        x = col * spacing
        y = row * spacing
        # Checkerboard rotation
        deg = rotation if (row + col) % 2 == 0 else (rotation + 90) % 360
        trees.append(ChristmasTree(x, y, deg))
    
    return trees

def find_optimal_spacing_for_n(n, min_spacing=0.30, max_spacing=1.0, step=0.01):
    """Find tightest collision-free spacing for given n."""
    print(f"\n=== Finding optimal spacing for n={n} ===")
    
    best_size = float('inf')
    best_config = None
    
    # Test different spacings with no rotation
    for spacing in np.arange(min_spacing, max_spacing, step):
        trees = pack_grid(n, spacing)
        if not check_collisions(trees):
            size = get_bounding_box_size(trees)
            if size < best_size:
                best_size = size
                best_config = ('grid', spacing, 0)
    
    # Test with different rotations
    for rotation in [15, 30, 45, 60]:
        for spacing in np.arange(min_spacing, max_spacing, step):
            trees = pack_grid_rotated(n, spacing, rotation)
            if not check_collisions(trees):
                size = get_bounding_box_size(trees)
                if size < best_size:
                    best_size = size
                    best_config = ('rotated', spacing, rotation)
    
    if best_config:
        print(f"n={n}: {best_config[0]} spacing={best_config[1]:.2f} rotation={best_config[2]}° → size={best_size:.4f}")
        return best_config
    else:
        print(f"n={n}: NO COLLISION-FREE CONFIG FOUND!")
        return None

if __name__ == "__main__":
    print("Finding optimal spacings for n=3 to 30...")
    print("=" * 60)
    
    results = {}
    for n in range(3, 31):
        config = find_optimal_spacing_for_n(n, min_spacing=0.50, max_spacing=1.0, step=0.01)
        if config:
            results[n] = config
    
    print("\n" + "=" * 60)
    print("SUMMARY OF OPTIMAL CONFIGURATIONS")
    print("=" * 60)
    for n, config in sorted(results.items()):
        print(f"n={n:3d}: {config[0]:8s} spacing={config[1]:.2f} rotation={config[2]:3.0f}°")
