"""
Pytest configuration and fixtures
"""

import pytest
import tempfile
import yaml
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.utils.config_manager import ConfigManager
from src.core.test_executor import AITestExecutor


@pytest.fixture
def temp_config_file():
    """Create a temporary configuration file"""
    config_data = {
        'framework': {
            'name': 'Test Framework',
            'version': '1.0.0',
            'debug': True
        },
        'appium': {
            'host': 'localhost',
            'port': 4723,
            'command_timeout': 60
        },
        'devices': {
            'android': {
                'platform_name': 'Android',
                'device_name': 'Test Device'
            }
        },
        'ai': {
            'provider': 'openai',
            'model': 'gpt-4',
            'openai': {
                'api_key': 'test_key'
            }
        },
        'logging': {
            'level': 'INFO',
            'file_path': './logs/test.log'
        },
        'element_finding': {
            'wait_timeout': 10,
            'strategies': ['id', 'xpath']
        },
        'vision': {
            'ocr_engine': 'tesseract',
            'confidence_threshold': 0.8
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config_data, f)
        config_path = f.name
    
    yield config_path
    
    # Cleanup
    Path(config_path).unlink()


@pytest.fixture
def config_manager(temp_config_file):
    """Create a ConfigManager instance with test configuration"""
    return ConfigManager(temp_config_file)


@pytest.fixture
def mock_device_manager():
    """Create a mock DeviceManager"""
    mock_manager = MagicMock()
    mock_manager.connect_device.return_value = 'test-session-123'
    mock_manager.disconnect_device.return_value = True
    mock_manager.get_driver.return_value = MagicMock()
    mock_manager.get_session_info.return_value = {
        'platform': 'android',
        'app_config': {'app_package': 'com.test.app'}
    }
    mock_manager.list_active_sessions.return_value = []
    mock_manager.take_screenshot.return_value = b'fake_screenshot_data'
    return mock_manager


@pytest.fixture
def mock_action_engine():
    """Create a mock ActionEngine"""
    mock_engine = MagicMock()
    mock_engine.tap.return_value = True
    mock_engine.input_text.return_value = True
    mock_engine.swipe.return_value = True
    mock_engine.scroll.return_value = True
    mock_engine.wait_for_element.return_value = True
    mock_engine.get_element_text.return_value = "Test Text"
    mock_engine.is_element_displayed.return_value = True
    return mock_engine


@pytest.fixture
def mock_element_finder():
    """Create a mock SmartElementFinder"""
    mock_finder = MagicMock()
    mock_finder.find_element_intelligent.return_value = {
        'element': MagicMock(),
        'method': 'id',
        'confidence': 1.0,
        'location': {'x': 100, 'y': 200},
        'size': {'width': 50, 'height': 30}
    }
    return mock_finder


@pytest.fixture
def mock_test_executor():
    """Create a mock AITestExecutor"""
    mock_executor = MagicMock()
    mock_executor.execute_natural_language_scenario.return_value = {
        'test_id': 'test-123',
        'test_name': 'Test Scenario',
        'status': 'passed',
        'duration': 10.5,
        'steps_executed': 3,
        'steps_passed': 3,
        'steps_failed': 0,
        'report_path': './reports/test-123_report.html',
        'screenshots': []
    }
    mock_executor.execute_structured_scenario.return_value = {
        'test_id': 'test-456',
        'test_name': 'Structured Test',
        'status': 'passed',
        'duration': 15.2,
        'steps_executed': 5,
        'steps_passed': 5,
        'steps_failed': 0,
        'report_path': './reports/test-456_report.html',
        'screenshots': []
    }
    mock_executor.get_execution_report.return_value = {
        'test_id': 'test-123',
        'status': 'passed'
    }
    mock_executor.get_status.return_value = {
        'framework_version': '1.0.0',
        'status': 'running',
        'active_sessions': 0,
        'active_tests': 0
    }
    mock_executor.list_devices.return_value = []
    return mock_executor


@pytest.fixture
def sample_test_scenario():
    """Sample test scenario for testing"""
    return {
        'name': 'Sample Test',
        'description': 'A sample test scenario',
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
            },
            {
                'action': 'verify_text',
                'target': 'welcome_message',
                'expected': 'Welcome',
                'description': 'Verify welcome message'
            }
        ]
    }


@pytest.fixture
def sample_app_config():
    """Sample app configuration for testing"""
    return {
        'platform': 'android',
        'app_package': 'com.example.testapp',
        'app_activity': 'com.example.MainActivity'
    }


@pytest.fixture
def sample_device_config():
    """Sample device configuration for testing"""
    return {
        'device_info': {
            'name': 'Test Device',
            'platform': 'android'
        },
        'capabilities': {
            'platformName': 'Android',
            'deviceName': 'Test Device',
            'automationName': 'UiAutomator2',
            'platformVersion': '11.0'
        }
    }


@pytest.fixture(autouse=True)
def setup_test_directories():
    """Setup test directories"""
    test_dirs = ['logs', 'reports', 'screenshots', 'data', 'temp']
    
    for dir_name in test_dirs:
        Path(dir_name).mkdir(exist_ok=True)
    
    yield
    
    # Cleanup is handled by individual tests if needed


@pytest.fixture
def mock_openai_client():
    """Create a mock OpenAI client"""
    mock_client = MagicMock()
    
    # Mock chat completion response
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = '{"test": "response"}'
    
    mock_client.chat.completions.create.return_value = mock_response
    
    return mock_client


@pytest.fixture
def mock_appium_driver():
    """Create a mock Appium WebDriver"""
    mock_driver = MagicMock()
    mock_driver.session_id = 'test-session-123'
    mock_driver.current_activity = 'com.test.MainActivity'
    mock_driver.current_package = 'com.test.app'
    mock_driver.page_source = '<hierarchy><node text="Test"/></hierarchy>'
    mock_driver.get_window_size.return_value = {'width': 1080, 'height': 1920}
    mock_driver.get_screenshot_as_png.return_value = b'fake_screenshot_data'
    
    # Mock element
    mock_element = MagicMock()
    mock_element.text = 'Test Element'
    mock_element.location = {'x': 100, 'y': 200}
    mock_element.size = {'width': 50, 'height': 30}
    mock_element.is_displayed.return_value = True
    mock_element.get_attribute.return_value = 'test_value'
    
    mock_driver.find_element.return_value = mock_element
    mock_driver.find_elements.return_value = [mock_element]
    
    return mock_driver


# Pytest markers for test categorization
pytest_plugins = []

def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as an end-to-end test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "android: mark test as Android specific"
    )
    config.addinivalue_line(
        "markers", "ios: mark test as iOS specific"
    )
    config.addinivalue_line(
        "markers", "ai: mark test as AI functionality test"
    )
    config.addinivalue_line(
        "markers", "api: mark test as API test"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on file paths"""
    for item in items:
        # Add markers based on file path
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
        
        # Add markers based on test name
        if "android" in item.name.lower():
            item.add_marker(pytest.mark.android)
        elif "ios" in item.name.lower():
            item.add_marker(pytest.mark.ios)
        
        if "ai" in item.name.lower():
            item.add_marker(pytest.mark.ai)
        
        if "api" in item.name.lower():
            item.add_marker(pytest.mark.api)
