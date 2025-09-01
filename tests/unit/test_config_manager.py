"""
Unit tests for ConfigManager
"""

import pytest
import tempfile
import yaml
from pathlib import Path
from unittest.mock import patch, mock_open

from src.utils.config_manager import ConfigManager


class TestConfigManager:
    """Test cases for ConfigManager"""
    
    def test_init_with_valid_config(self):
        """Test initialization with valid config file"""
        config_data = {
            'framework': {'name': 'test'},
            'appium': {'host': 'localhost', 'port': 4723},
            'devices': {},
            'ai': {'provider': 'openai'},
            'logging': {'level': 'INFO'}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            assert config_manager.get_config() == config_data
        finally:
            Path(config_path).unlink()
    
    def test_init_with_missing_config(self):
        """Test initialization with missing config file"""
        with pytest.raises(FileNotFoundError):
            ConfigManager('nonexistent.yaml')
    
    def test_get_nested_value(self):
        """Test getting nested configuration values"""
        config_data = {
            'ai': {
                'openai': {
                    'api_key': 'test_key'
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            assert config_manager.get('ai.openai.api_key') == 'test_key'
            assert config_manager.get('ai.openai.missing', 'default') == 'default'
        finally:
            Path(config_path).unlink()
    
    def test_set_nested_value(self):
        """Test setting nested configuration values"""
        config_data = {'test': {}}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            config_manager.set('test.new_key', 'new_value')
            assert config_manager.get('test.new_key') == 'new_value'
        finally:
            Path(config_path).unlink()
    
    @patch.dict('os.environ', {'TEST_VAR': 'test_value'})
    def test_environment_variable_substitution(self):
        """Test environment variable substitution"""
        config_data = {
            'test': {
                'env_var': '${TEST_VAR}',
                'env_var_with_default': '${MISSING_VAR:default_value}'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            assert config_manager.get('test.env_var') == 'test_value'
            assert config_manager.get('test.env_var_with_default') == 'default_value'
        finally:
            Path(config_path).unlink()
    
    def test_load_device_config(self):
        """Test loading device configuration"""
        device_config = {
            'device_info': {'platform': 'android'},
            'capabilities': {'platformName': 'Android'}
        }
        
        # Create temporary device config file
        device_config_dir = Path('config/device_configs')
        device_config_dir.mkdir(parents=True, exist_ok=True)
        device_config_path = device_config_dir / 'test_device.yaml'
        
        with open(device_config_path, 'w') as f:
            yaml.dump(device_config, f)
        
        # Create main config
        main_config = {
            'framework': {'name': 'test'},
            'appium': {'host': 'localhost'},
            'devices': {},
            'ai': {},
            'logging': {}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(main_config, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            loaded_config = config_manager.load_device_config('test_device')
            assert loaded_config == device_config
        finally:
            Path(config_path).unlink()
            device_config_path.unlink()
            # Clean up directory if empty
            try:
                device_config_dir.rmdir()
                device_config_dir.parent.rmdir()
            except OSError:
                pass
    
    def test_load_app_profile(self):
        """Test loading app profile configuration"""
        app_profile = {
            'app_info': {'name': 'Test App'},
            'elements': {'login_button': 'id:login'}
        }
        
        # Create temporary app profile file
        app_profile_dir = Path('config/app_profiles')
        app_profile_dir.mkdir(parents=True, exist_ok=True)
        app_profile_path = app_profile_dir / 'test_app.yaml'
        
        with open(app_profile_path, 'w') as f:
            yaml.dump(app_profile, f)
        
        # Create main config
        main_config = {
            'framework': {'name': 'test'},
            'appium': {'host': 'localhost'},
            'devices': {},
            'ai': {},
            'logging': {}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(main_config, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            loaded_profile = config_manager.load_app_profile('test_app')
            assert loaded_profile == app_profile
        finally:
            Path(config_path).unlink()
            app_profile_path.unlink()
            # Clean up directory if empty
            try:
                app_profile_dir.rmdir()
                app_profile_dir.parent.rmdir()
            except OSError:
                pass
    
    def test_validate_config_valid(self):
        """Test config validation with valid config"""
        config_data = {
            'framework': {'name': 'test'},
            'appium': {'host': 'localhost', 'port': 4723},
            'devices': {},
            'ai': {'provider': 'openai', 'openai': {'api_key': 'test_key'}},
            'logging': {'level': 'INFO'}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            assert config_manager.validate_config() == True
        finally:
            Path(config_path).unlink()
    
    def test_validate_config_missing_section(self):
        """Test config validation with missing required section"""
        config_data = {
            'framework': {'name': 'test'},
            # Missing other required sections
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            with pytest.raises(ValueError, match="Missing required configuration section"):
                config_manager.validate_config()
        finally:
            Path(config_path).unlink()
    
    def test_validate_config_missing_openai_key(self):
        """Test config validation with missing OpenAI API key"""
        config_data = {
            'framework': {'name': 'test'},
            'appium': {'host': 'localhost'},
            'devices': {},
            'ai': {'provider': 'openai', 'openai': {}},  # Missing API key
            'logging': {}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            with pytest.raises(ValueError, match="OpenAI API key is required"):
                config_manager.validate_config()
        finally:
            Path(config_path).unlink()
    
    def test_save_config(self):
        """Test saving configuration to file"""
        config_data = {
            'framework': {'name': 'test'},
            'appium': {'host': 'localhost'},
            'devices': {},
            'ai': {},
            'logging': {}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            config_manager = ConfigManager(config_path)
            config_manager.set('framework.version', '1.0.0')
            
            # Save to new file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f2:
                output_path = f2.name
            
            config_manager.save_config(output_path)
            
            # Verify saved config
            with open(output_path, 'r') as f:
                saved_config = yaml.safe_load(f)
            
            assert saved_config['framework']['version'] == '1.0.0'
            
        finally:
            Path(config_path).unlink()
            Path(output_path).unlink()


if __name__ == '__main__':
    pytest.main([__file__])
