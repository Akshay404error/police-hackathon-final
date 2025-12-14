"""
KANDARI - Configuration Loader
Load and manage application configuration from YAML files
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file (optional)
        
    Returns:
        Configuration dictionary
    """
    # Default config path
    if not config_path:
        project_root = Path(__file__).parent.parent
        config_path = project_root / "config" / "settings.yaml"
    
    config_file = Path(config_path)
    
    if not config_file.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return get_default_config()
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        logger.info(f"Configuration loaded from {config_path}")
        return config or {}
        
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return get_default_config()


def get_default_config() -> Dict[str, Any]:
    """
    Get default configuration.
    
    Returns:
        Default configuration dictionary
    """
    return {
        'app': {
            'name': 'KANDARI',
            'version': '1.0.0',
            'environment': 'development',
            'debug': True
        },
        'tor': {
            'consensus_update_interval': 3600,
            'descriptor_update_interval': 1800,
            'max_concurrent_requests': 10,
            'request_timeout': 30,
            'retry_attempts': 3,
            'retry_delay': 5,
            'batch_size': 100
        },
        'mongodb': {
            'uri': 'mongodb://localhost:27017',
            'database': 'kandari',
            'collections': {
                'relays': 'relays',
                'consensus': 'consensus',
                'descriptors': 'descriptors',
                'anomalies': 'anomalies',
                'analysis': 'analysis',
                'reports': 'reports'
            }
        },
        'logging': {
            'level': 'INFO',
            'file_enabled': True,
            'file_path': 'logs/kandari.log',
            'file_rotation': '100 MB',
            'file_retention': '30 days'
        }
    }


def get_config_value(config: Dict[str, Any], *keys, default=None) -> Any:
    """
    Get nested configuration value safely.
    
    Args:
        config: Configuration dictionary
        *keys: Nested keys to traverse
        default: Default value if key not found
        
    Returns:
        Configuration value or default
    """
    value = config
    
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default
    
    return value
