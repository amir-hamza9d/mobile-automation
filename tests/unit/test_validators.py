"""
Unit tests for validation utilities
"""

import pytest
from src.utils.validators import (
    TestScenarioValidator,
    AppConfigValidator,
    DeviceConfigValidator,
    validate_test_scenario,
    validate_app_config,
    validate_device_config
)


class TestTestScenarioValidator:
    """Test cases for TestScenarioValidator"""
    
    def test_valid_scenario(self):
        """Test validation of valid test scenario"""
        scenario = {
            'name': 'Test Login',
            'description': 'Test user login functionality',
            'steps': [
                {
                    'action': 'tap',
                    'target': 'login_button',
                    'description': 'Tap login button'
                },
                {
                    'action': 'input_text',
                    'target': 'username_field',
                    'value': 'testuser',
                    'description': 'Enter username'
                }
            ],
            'app_config': {
                'platform': 'android',
                'app_package': 'com.example.app'
            }
        }
        
        validator = TestScenarioValidator()
        assert validator.validate(scenario) == True
        assert len(validator.get_errors()) == 0
    
    def test_missing_name(self):
        """Test validation with missing scenario name"""
        scenario = {
            'steps': [
                {
                    'action': 'tap',
                    'target': 'button',
                    'description': 'Tap button'
                }
            ]
        }
        
        validator = TestScenarioValidator()
        assert validator.validate(scenario) == False
        errors = validator.get_errors()
        assert any('name is required' in error for error in errors)
    
    def test_missing_steps(self):
        """Test validation with missing steps"""
        scenario = {
            'name': 'Test Scenario'
        }
        
        validator = TestScenarioValidator()
        assert validator.validate(scenario) == False
        errors = validator.get_errors()
        assert any('must have at least one step' in error for error in errors)
    
    def test_invalid_step_action(self):
        """Test validation with invalid step action"""
        scenario = {
            'name': 'Test Scenario',
            'steps': [
                {
                    'action': 'invalid_action',
                    'description': 'Invalid action'
                }
            ]
        }
        
        validator = TestScenarioValidator()
        assert validator.validate(scenario) == False
        errors = validator.get_errors()
        assert any('invalid action' in error for error in errors)
    
    def test_missing_step_target(self):
        """Test validation with missing step target"""
        scenario = {
            'name': 'Test Scenario',
            'steps': [
                {
                    'action': 'tap',
                    'description': 'Tap something'
                    # Missing target
                }
            ]
        }
        
        validator = TestScenarioValidator()
        assert validator.validate(scenario) == False
        errors = validator.get_errors()
        assert any('target is required' in error for error in errors)
    
    def test_missing_input_value(self):
        """Test validation with missing input value"""
        scenario = {
            'name': 'Test Scenario',
            'steps': [
                {
                    'action': 'input_text',
                    'target': 'field',
                    'description': 'Enter text'
                    # Missing value
                }
            ]
        }
        
        validator = TestScenarioValidator()
        assert validator.validate(scenario) == False
        errors = validator.get_errors()
        assert any('value is required' in error for error in errors)


class TestAppConfigValidator:
    """Test cases for AppConfigValidator"""
    
    def test_valid_android_config(self):
        """Test validation of valid Android app config"""
        config = {
            'platform': 'android',
            'app_package': 'com.example.app',
            'app_activity': 'com.example.MainActivity'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == True
        assert len(validator.get_errors()) == 0
    
    def test_valid_ios_config(self):
        """Test validation of valid iOS app config"""
        config = {
            'platform': 'ios',
            'bundle_id': 'com.example.app'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == True
        assert len(validator.get_errors()) == 0
    
    def test_missing_platform(self):
        """Test validation with missing platform"""
        config = {
            'app_package': 'com.example.app'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Platform is required' in error for error in errors)
    
    def test_invalid_platform(self):
        """Test validation with invalid platform"""
        config = {
            'platform': 'windows',
            'app_package': 'com.example.app'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Platform must be' in error for error in errors)
    
    def test_missing_android_package(self):
        """Test validation with missing Android package"""
        config = {
            'platform': 'android'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Android app package is required' in error for error in errors)
    
    def test_missing_ios_bundle_id(self):
        """Test validation with missing iOS bundle ID"""
        config = {
            'platform': 'ios'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('iOS bundle ID is required' in error for error in errors)
    
    def test_invalid_package_format(self):
        """Test validation with invalid package format"""
        config = {
            'platform': 'android',
            'app_package': 'invalid-package-name'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Invalid Android package name format' in error for error in errors)
    
    def test_invalid_bundle_id_format(self):
        """Test validation with invalid bundle ID format"""
        config = {
            'platform': 'ios',
            'bundle_id': 'invalid-bundle-id'
        }
        
        validator = AppConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Invalid iOS bundle ID format' in error for error in errors)


class TestDeviceConfigValidator:
    """Test cases for DeviceConfigValidator"""
    
    def test_valid_device_config(self):
        """Test validation of valid device config"""
        config = {
            'device_info': {
                'platform': 'android'
            },
            'capabilities': {
                'platformName': 'Android',
                'deviceName': 'Android Emulator',
                'automationName': 'UiAutomator2',
                'platformVersion': '11.0'
            }
        }
        
        validator = DeviceConfigValidator()
        assert validator.validate(config) == True
        assert len(validator.get_errors()) == 0
    
    def test_missing_device_info(self):
        """Test validation with missing device info"""
        config = {
            'capabilities': {
                'platformName': 'Android',
                'deviceName': 'Android Emulator',
                'automationName': 'UiAutomator2'
            }
        }
        
        validator = DeviceConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Device platform is required' in error for error in errors)
    
    def test_missing_capabilities(self):
        """Test validation with missing capabilities"""
        config = {
            'device_info': {
                'platform': 'android'
            }
        }
        
        validator = DeviceConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Device capabilities are required' in error for error in errors)
    
    def test_missing_required_capability(self):
        """Test validation with missing required capability"""
        config = {
            'device_info': {
                'platform': 'android'
            },
            'capabilities': {
                'platformName': 'Android',
                'deviceName': 'Android Emulator'
                # Missing automationName
            }
        }
        
        validator = DeviceConfigValidator()
        assert validator.validate(config) == False
        errors = validator.get_errors()
        assert any('Required capability missing: automationName' in error for error in errors)


class TestValidationFunctions:
    """Test cases for validation functions"""
    
    def test_validate_test_scenario_function(self):
        """Test validate_test_scenario function"""
        scenario = {
            'name': 'Test',
            'steps': [
                {
                    'action': 'tap',
                    'target': 'button',
                    'description': 'Tap button'
                }
            ]
        }
        
        errors = validate_test_scenario(scenario)
        assert len(errors) == 0
    
    def test_validate_app_config_function(self):
        """Test validate_app_config function"""
        config = {
            'platform': 'android',
            'app_package': 'com.example.app'
        }
        
        errors = validate_app_config(config)
        assert len(errors) == 0
    
    def test_validate_device_config_function(self):
        """Test validate_device_config function"""
        config = {
            'device_info': {
                'platform': 'android'
            },
            'capabilities': {
                'platformName': 'Android',
                'deviceName': 'Android Emulator',
                'automationName': 'UiAutomator2'
            }
        }
        
        errors = validate_device_config(config)
        assert len(errors) == 0


if __name__ == '__main__':
    pytest.main([__file__])
