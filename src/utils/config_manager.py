"""
Configuration Manager for AI Mobile Automation Framework
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


class ConfigManager:
    """Manages configuration loading and environment variable substitution"""
    
    def __init__(self, config_path: str = "config/default_config.yaml"):
        """
        Initialize configuration manager
        
        Args:
            config_path: Path to the main configuration file
        """
        self.config_path = Path(config_path)
        self.config = {}
        self._load_environment()
        self._load_config()
    
    def _load_environment(self):
        """Load environment variables from .env file"""
        env_file = Path(".env")
        if env_file.exists():
            load_dotenv(env_file)
    
    def _load_config(self):
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            
            # Substitute environment variables
            self._substitute_env_vars(self.config)
            
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in configuration file: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to load configuration: {e}")
    
    def _substitute_env_vars(self, obj: Any) -> Any:
        """Recursively substitute environment variables in configuration"""
        if isinstance(obj, dict):
            return {key: self._substitute_env_vars(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._substitute_env_vars(item) for item in obj]
        elif isinstance(obj, str) and obj.startswith("${") and obj.endswith("}"):
            # Extract environment variable name
            env_var = obj[2:-1]
            default_value = None
            
            # Handle default values (e.g., ${VAR_NAME:default_value})
            if ":" in env_var:
                env_var, default_value = env_var.split(":", 1)
            
            return os.getenv(env_var, default_value)
        else:
            return obj
    
    def get_config(self) -> Dict[str, Any]:
        """Get the complete configuration"""
        return self.config.copy()
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        
        Args:
            key_path: Dot-separated path to the configuration key (e.g., 'ai.openai.api_key')
            default: Default value if key is not found
            
        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any):
        """
        Set configuration value using dot notation
        
        Args:
            key_path: Dot-separated path to the configuration key
            value: Value to set
        """
        keys = key_path.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # Set the value
        config[keys[-1]] = value
    
    def load_device_config(self, device_name: str) -> Dict[str, Any]:
        """
        Load device-specific configuration
        
        Args:
            device_name: Name of the device configuration file (without extension)
            
        Returns:
            Device configuration dictionary
        """
        device_config_path = Path(f"config/device_configs/{device_name}.yaml")
        
        if not device_config_path.exists():
            raise FileNotFoundError(f"Device configuration not found: {device_config_path}")
        
        try:
            with open(device_config_path, 'r', encoding='utf-8') as f:
                device_config = yaml.safe_load(f)
            
            self._substitute_env_vars(device_config)
            return device_config
            
        except Exception as e:
            raise RuntimeError(f"Failed to load device configuration: {e}")
    
    def load_app_profile(self, app_name: str) -> Dict[str, Any]:
        """
        Load application profile configuration
        
        Args:
            app_name: Name of the app profile file (without extension)
            
        Returns:
            App profile configuration dictionary
        """
        app_profile_path = Path(f"config/app_profiles/{app_name}.yaml")
        
        if not app_profile_path.exists():
            raise FileNotFoundError(f"App profile not found: {app_profile_path}")
        
        try:
            with open(app_profile_path, 'r', encoding='utf-8') as f:
                app_profile = yaml.safe_load(f)
            
            self._substitute_env_vars(app_profile)
            return app_profile
            
        except Exception as e:
            raise RuntimeError(f"Failed to load app profile: {e}")
    
    def save_config(self, output_path: Optional[str] = None):
        """
        Save current configuration to file
        
        Args:
            output_path: Path to save configuration (defaults to original path)
        """
        save_path = Path(output_path) if output_path else self.config_path
        
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
        except Exception as e:
            raise RuntimeError(f"Failed to save configuration: {e}")
    
    def validate_config(self) -> bool:
        """
        Validate configuration completeness
        
        Returns:
            True if configuration is valid
        """
        required_sections = [
            'framework',
            'appium',
            'devices',
            'ai',
            'logging'
        ]
        
        for section in required_sections:
            if section not in self.config:
                raise ValueError(f"Missing required configuration section: {section}")
        
        # Validate AI configuration
        ai_config = self.config.get('ai', {})
        if ai_config.get('provider') == 'openai':
            if not ai_config.get('openai', {}).get('api_key'):
                raise ValueError("OpenAI API key is required when using OpenAI provider")
        
        return True
