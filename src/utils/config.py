"""
Configuration management utilities.
"""

import yaml
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration manager."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to config file
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load config from file."""
        if not self.config_path.exists():
            # Return default config
            return self._default_config()
        
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            'tree': {
                'trunk_width': 0.05,
                'trunk_height': 0.1,
                'canopy_base_width': 0.4,
                'canopy_height': 0.6,
            },
            'optimization': {
                'random_seed': 42,
                'max_coordinate': 100.0,
                'greedy': {
                    'ordering_strategies': ['largest_first', 'random', 'boundary_first'],
                    'num_random_restarts': 10,
                },
                'simulated_annealing': {
                    'initial_temperature': 10.0,
                    'cooling_rate': 0.95,
                    'iterations_per_temp': 100,
                    'min_temperature': 0.01,
                    'max_iterations': 50000,
                },
                'local_search': {
                    'max_iterations': 1000,
                    'translation_step': 0.01,
                    'rotation_step': 5.0,
                },
                'time_budgets': {
                    'small': 300,
                    'medium': 120,
                    'large': 60,
                },
            },
            'submission': {
                'prefix': 's',
                'precision': 6,
            },
            'parallel': {
                'num_workers': -1,
            },
            'experiments': {
                'output_dir': 'experiments',
                'save_plots': True,
                'save_metrics': True,
            },
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated key.
        
        Args:
            key: Dot-separated key (e.g., 'optimization.random_seed')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def __getitem__(self, key: str) -> Any:
        """Get config value using dict syntax."""
        return self.get(key)
