"""
Validation utilities for AI Mobile Automation Framework
"""

import re
import json
from typing import Dict, List, Optional, Any, Union
from pathlib import Path
import jsonschema

from src.utils.logger import get_logger


class ValidationError(Exception):
    """Custom validation error"""
    pass


class Validator:
    """Base validator class"""
    
    def __init__(self):
        self.logger = get_logger("validator")
        self.errors = []
    
    def validate(self, data: Any) -> bool:
        """
        Validate data
        
        Args:
            data: Data to validate
            
        Returns:
            True if valid
        """
        self.errors = []
        return self._validate(data)
    
    def _validate(self, data: Any) -> bool:
        """Override in subclasses"""
        raise NotImplementedError
    
    def get_errors(self) -> List[str]:
        """Get validation errors"""
        return self.errors.copy()
    
    def add_error(self, error: str):
        """Add validation error"""
        self.errors.append(error)


class TestScenarioValidator(Validator):
    """Validator for test scenarios"""
    
    def _validate(self, scenario: Dict[str, Any]) -> bool:
        """Validate test scenario"""
        
        # Check required fields
        if not scenario.get('name'):
            self.add_error("Test scenario name is required")
        
        if not scenario.get('steps'):
            self.add_error("Test scenario must have at least one step")
        elif not isinstance(scenario['steps'], list):
            self.add_error("Test steps must be a list")
        
        # Validate steps
        steps = scenario.get('steps', [])
        for i, step in enumerate(steps):
            self._validate_step(step, i + 1)
        
        # Validate app config if present
        app_config = scenario.get('app_config')
        if app_config:
            app_validator = AppConfigValidator()
            if not app_validator.validate(app_config):
                for error in app_validator.get_errors():
                    self.add_error(f"App config: {error}")
        
        return len(self.errors) == 0
    
    def _validate_step(self, step: Dict[str, Any], step_number: int):
        """Validate individual test step"""
        
        if not isinstance(step, dict):
            self.add_error(f"Step {step_number}: must be a dictionary")
            return
        
        # Required fields
        if not step.get('action'):
            self.add_error(f"Step {step_number}: action is required")
        
        if not step.get('description'):
            self.add_error(f"Step {step_number}: description is required")
        
        # Validate action type
        action = step.get('action', '').lower()
        valid_actions = [
            'tap', 'click', 'input_text', 'type', 'swipe', 'scroll',
            'wait', 'verify_text', 'verify_element', 'launch_app',
            'close_app', 'go_back', 'long_press'
        ]
        
        if action and action not in valid_actions:
            self.add_error(f"Step {step_number}: invalid action '{action}'. Valid actions: {', '.join(valid_actions)}")
        
        # Validate action-specific requirements
        if action in ['tap', 'click', 'input_text', 'verify_text', 'verify_element']:
            if not step.get('target'):
                self.add_error(f"Step {step_number}: target is required for action '{action}'")
        
        if action in ['input_text', 'type']:
            if not step.get('value'):
                self.add_error(f"Step {step_number}: value is required for action '{action}'")
        
        if action == 'wait':
            duration = step.get('duration', step.get('value'))
            if duration:
                try:
                    float(duration)
                except (ValueError, TypeError):
                    self.add_error(f"Step {step_number}: wait duration must be a number")


class AppConfigValidator(Validator):
    """Validator for app configurations"""
    
    def _validate(self, app_config: Dict[str, Any]) -> bool:
        """Validate app configuration"""
        
        # Check platform
        platform = app_config.get('platform')
        if not platform:
            self.add_error("Platform is required")
        elif platform not in ['android', 'ios']:
            self.add_error("Platform must be 'android' or 'ios'")
        
        # Platform-specific validation
        if platform == 'android':
            if not app_config.get('app_package'):
                self.add_error("Android app package is required")
            else:
                # Validate package name format
                package = app_config['app_package']
                if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$', package):
                    self.add_error("Invalid Android package name format")
        
        elif platform == 'ios':
            if not app_config.get('bundle_id'):
                self.add_error("iOS bundle ID is required")
            else:
                # Validate bundle ID format
                bundle_id = app_config['bundle_id']
                if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$', bundle_id):
                    self.add_error("Invalid iOS bundle ID format")
        
        # Validate app path if provided
        app_path = app_config.get('app_path')
        if app_path:
            if not Path(app_path).exists():
                self.add_error(f"App path does not exist: {app_path}")
        
        return len(self.errors) == 0


class DeviceConfigValidator(Validator):
    """Validator for device configurations"""
    
    def _validate(self, device_config: Dict[str, Any]) -> bool:
        """Validate device configuration"""
        
        # Check device info
        device_info = device_config.get('device_info', {})
        if not device_info.get('platform'):
            self.add_error("Device platform is required")
        
        # Check capabilities
        capabilities = device_config.get('capabilities', {})
        if not capabilities:
            self.add_error("Device capabilities are required")
        
        # Validate required capabilities
        required_caps = ['platformName', 'deviceName', 'automationName']
        for cap in required_caps:
            if not capabilities.get(cap):
                self.add_error(f"Required capability missing: {cap}")
        
        # Platform-specific validation
        platform = capabilities.get('platformName', '').lower()
        if platform == 'android':
            if not capabilities.get('platformVersion'):
                self.add_error("Android platform version is required")
        elif platform == 'ios':
            if not capabilities.get('platformVersion'):
                self.add_error("iOS platform version is required")
        
        return len(self.errors) == 0


class JSONSchemaValidator(Validator):
    """JSON Schema validator"""
    
    def __init__(self, schema: Dict[str, Any]):
        super().__init__()
        self.schema = schema
    
    def _validate(self, data: Any) -> bool:
        """Validate data against JSON schema"""
        try:
            jsonschema.validate(data, self.schema)
            return True
        except jsonschema.ValidationError as e:
            self.add_error(f"Schema validation error: {e.message}")
            return False
        except jsonschema.SchemaError as e:
            self.add_error(f"Invalid schema: {e.message}")
            return False


class ConfigValidator(Validator):
    """Validator for framework configuration"""
    
    def _validate(self, config: Dict[str, Any]) -> bool:
        """Validate framework configuration"""
        
        # Check required sections
        required_sections = ['framework', 'appium', 'devices', 'ai', 'logging']
        for section in required_sections:
            if section not in config:
                self.add_error(f"Missing required configuration section: {section}")
        
        # Validate framework section
        framework = config.get('framework', {})
        if not framework.get('name'):
            self.add_error("Framework name is required")
        
        # Validate Appium section
        appium = config.get('appium', {})
        if not appium.get('host'):
            self.add_error("Appium host is required")
        
        port = appium.get('port')
        if port and not isinstance(port, int):
            self.add_error("Appium port must be an integer")
        
        # Validate AI section
        ai = config.get('ai', {})
        provider = ai.get('provider')
        if provider == 'openai':
            openai_config = ai.get('openai', {})
            if not openai_config.get('api_key'):
                self.add_error("OpenAI API key is required when using OpenAI provider")
        
        # Validate logging section
        logging = config.get('logging', {})
        log_level = logging.get('level')
        if log_level and log_level not in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
            self.add_error("Invalid log level")
        
        return len(self.errors) == 0


# Validation schemas
TEST_SCENARIO_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "description": {"type": "string"},
        "steps": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "minLength": 1},
                    "target": {"type": "string"},
                    "value": {"type": "string"},
                    "description": {"type": "string", "minLength": 1},
                    "timeout": {"type": "number", "minimum": 0}
                },
                "required": ["action", "description"]
            }
        },
        "app_config": {
            "type": "object",
            "properties": {
                "platform": {"type": "string", "enum": ["android", "ios"]},
                "app_package": {"type": "string"},
                "bundle_id": {"type": "string"}
            },
            "required": ["platform"]
        }
    },
    "required": ["name", "steps"]
}

APP_CONFIG_SCHEMA = {
    "type": "object",
    "properties": {
        "platform": {"type": "string", "enum": ["android", "ios"]},
        "app_package": {"type": "string"},
        "app_activity": {"type": "string"},
        "bundle_id": {"type": "string"},
        "app_path": {"type": "string"},
        "app_name": {"type": "string"},
        "app_version": {"type": "string"}
    },
    "required": ["platform"]
}


def validate_test_scenario(scenario: Dict[str, Any]) -> List[str]:
    """
    Validate test scenario
    
    Args:
        scenario: Test scenario data
        
    Returns:
        List of validation errors
    """
    validator = TestScenarioValidator()
    validator.validate(scenario)
    return validator.get_errors()


def validate_app_config(app_config: Dict[str, Any]) -> List[str]:
    """
    Validate app configuration
    
    Args:
        app_config: App configuration data
        
    Returns:
        List of validation errors
    """
    validator = AppConfigValidator()
    validator.validate(app_config)
    return validator.get_errors()


def validate_device_config(device_config: Dict[str, Any]) -> List[str]:
    """
    Validate device configuration
    
    Args:
        device_config: Device configuration data
        
    Returns:
        List of validation errors
    """
    validator = DeviceConfigValidator()
    validator.validate(device_config)
    return validator.get_errors()


def validate_json_schema(data: Any, schema: Dict[str, Any]) -> List[str]:
    """
    Validate data against JSON schema
    
    Args:
        data: Data to validate
        schema: JSON schema
        
    Returns:
        List of validation errors
    """
    validator = JSONSchemaValidator(schema)
    validator.validate(data)
    return validator.get_errors()


def validate_framework_config(config: Dict[str, Any]) -> List[str]:
    """
    Validate framework configuration
    
    Args:
        config: Framework configuration
        
    Returns:
        List of validation errors
    """
    validator = ConfigValidator()
    validator.validate(config)
    return validator.get_errors()
