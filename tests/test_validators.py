"""
Unit tests for validators.
"""

import pytest
import pandas as pd
from src.validators import SubmissionValidator, MetricCalculator
from src.geometry import ChristmasTree


def test_validator_format():
    """Test submission format validation."""
    validator = SubmissionValidator()
    
    # Valid format
    valid_df = pd.DataFrame({
        'id': ['001_0', '002_0', '002_1'],
        'x': ['s0.0', 's1.0', 's2.0'],
        'y': ['s0.0', 's1.0', 's2.0'],
        'deg': ['s0.0', 's90.0', 's180.0'],
    })
    
    assert validator.validate_format(valid_df)
    
    # Invalid format (missing 's' prefix)
    invalid_df = pd.DataFrame({
        'id': ['001_0'],
        'x': ['0.0'],  # Missing 's'
        'y': ['s0.0'],
        'deg': ['s0.0'],
    })
    
    assert not validator.validate_format(invalid_df)


def test_metric_calculator():
    """Test metric calculation."""
    # Create simple submission
    df = pd.DataFrame({
        'id': ['001_0'],
        'x': ['s0.0'],
        'y': ['s0.0'],
        'deg': ['s0.0'],
    })
    
    # Calculate score
    # This should not raise an error
    try:
        score = MetricCalculator.calculate_score(df)
        assert score > 0
    except Exception as e:
        pytest.fail(f"Metric calculation failed: {e}")


def test_per_n_scores():
    """Test per-n score calculation."""
    df = pd.DataFrame({
        'id': ['001_0', '002_0', '002_1'],
        'x': ['s0.0', 's0.0', 's1.0'],
        'y': ['s0.0', 's0.0', 's1.0'],
        'deg': ['s0.0', 's0.0', 's0.0'],
    })
    
    scores = MetricCalculator.calculate_per_n_scores(df)
    
    assert 1 in scores
    assert 2 in scores
    assert 's' in scores[1]
    assert 's2_over_n' in scores[1]
