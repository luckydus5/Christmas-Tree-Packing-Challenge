# Quick Start Guide

This notebook demonstrates the basic usage of the Christmas Tree Packing solution.

## Setup

```python
import sys
sys.path.append('..')

from src.geometry import ChristmasTree, calculate_square_side, normalize_positions
from src.packers import pack_trees_greedy, pack_trees_compact
from src.optimizers import SimulatedAnnealing, LocalSearch
from src.validators import SubmissionValidator, MetricCalculator
from src.utils import SubmissionIO, plot_trees
import pandas as pd
```

## Example 1: Create and Visualize a Single Tree

```python
# Create a tree at origin
tree = ChristmasTree(x=0, y=0, deg=0)

# Visualize
plot_trees([tree], title="Single Christmas Tree")
```

## Example 2: Pack Multiple Trees with Greedy Algorithm

```python
# Pack 5 trees using spiral strategy
trees = pack_trees_greedy(n=5, strategy="spiral", seed=42)

# Normalize positions to center
normalize_positions(trees)

# Calculate metrics
s = calculate_square_side(trees)
score = (s * s) / len(trees)

print(f"Number of trees: {len(trees)}")
print(f"Square side: {s:.4f}")
print(f"Normalized score (s²/n): {score:.4f}")

# Visualize
plot_trees(trees, title=f"5 Trees - Greedy Packing")
```

## Example 3: Optimize with Simulated Annealing

```python
# Start with greedy baseline
initial_trees = pack_trees_greedy(n=10, strategy="spiral", seed=42)

# Optimize with SA
sa = SimulatedAnnealing(
    initial_temp=5.0,
    cooling_rate=0.95,
    iterations_per_temp=50,
    min_temp=0.1,
    max_iterations=5000,
    seed=42
)

optimized_trees = sa.optimize(initial_trees)
normalize_positions(optimized_trees)

# Compare scores
initial_s = calculate_square_side(initial_trees)
optimized_s = calculate_square_side(optimized_trees)

print(f"Initial square side: {initial_s:.4f}")
print(f"Optimized square side: {optimized_s:.4f}")
print(f"Improvement: {((initial_s - optimized_s) / initial_s * 100):.2f}%")

# Visualize both
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Plot initial
plot_trees(initial_trees, title=f"Initial (s={initial_s:.3f})")

# Plot optimized
plot_trees(optimized_trees, title=f"Optimized (s={optimized_s:.3f})")
```

## Example 4: Generate Full Submission

```python
# Generate baseline for all puzzles (1-10 for quick demo)
trees_dict = {}

for n in range(1, 11):
    print(f"Packing {n} trees...")
    trees = pack_trees_greedy(n, strategy="spiral", seed=42 + n)
    normalize_positions(trees)
    trees_dict[n] = trees

# Save to CSV
output_path = "demo_submission.csv"
SubmissionIO.write_submission(output_path, trees_dict, precision=6)

print(f"Submission saved to {output_path}")
```

## Example 5: Validate Submission

```python
# Load submission
df = SubmissionIO.read_submission("demo_submission.csv")

# Validate
validator = SubmissionValidator()
is_valid = validator.validate_submission(df, check_collisions=True)

if is_valid:
    print("✓ Submission is valid!")
else:
    print("✗ Validation errors:")
    for error in validator.get_errors():
        print(f"  - {error}")

# Calculate score
score = MetricCalculator.calculate_score(df)
print(f"\nTotal Score: {score:.6f}")

# Get per-n breakdown
per_n = MetricCalculator.calculate_per_n_scores(df)
for n, metrics in sorted(per_n.items()):
    print(f"n={n}: s={metrics['s']:.4f}, s²/n={metrics['s2_over_n']:.4f}")
```

## Example 6: Analyze Sample Submission

```python
# Load the provided sample submission
df = SubmissionIO.read_submission("../sample_submission.csv")

# Calculate total score
total_score = MetricCalculator.calculate_score(df)
print(f"Sample Submission Score: {total_score:.6f}")

# Find worst cases
worst = MetricCalculator.find_worst_puzzles(df, top_k=5)
print("\nWorst 5 puzzles:")
for n, score in worst:
    print(f"  n={n}: s²/n={score:.6f}")

# Visualize a few examples
for n in [1, 10, 50, 100]:
    trees = SubmissionIO.trees_from_submission(df, n)
    plot_trees(trees, title=f"Sample Submission - {n} Trees")
```

## Running from Command Line

Instead of using this notebook, you can also use the command-line interface:

```bash
# Generate baseline
python main.py baseline --output submissions/baseline.csv --strategy spiral

# Optimize submission
python main.py optimize --method sa --output submissions/optimized.csv

# Analyze submission
python main.py analyze --submission submissions/baseline.csv --output-dir experiments/baseline_analysis
```
