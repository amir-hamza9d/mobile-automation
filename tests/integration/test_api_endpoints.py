"""
Integration tests for API endpoints
"""

import pytest
import json
import tempfile
import yaml
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.api.routes import create_app
from src.utils.config_manager import ConfigManager


@pytest.fixture
def app():
    """Create test Flask app"""
    config = {
        'api': {
            'cors_enabled': True,
            'debug': True
        },
        'framework': {'name': 'test'},
        'appium': {'host': 'localhost'},
        'devices': {},
        'ai': {},
        'logging': {}
    }
    
    app = create_app(config)
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


class TestHealthEndpoint:
    """Test cases for health endpoint"""
    
    def test_health_check_success(self, client):
        """Test successful health check"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.get_status.return_value = {
                'framework_version': '1.0.0',
                'status': 'running'
            }
            mock_executor.return_value = mock_instance
            
            response = client.get('/api/system/health')
            assert response.status_code == 200
            
            data = json.loads(response.data)
            assert data['status'] == 'healthy'
            assert 'timestamp' in data
            assert 'framework_status' in data
    
    def test_health_check_failure(self, client):
        """Test health check with failure"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_executor.side_effect = Exception("Test error")
            
            response = client.get('/api/system/health')
            assert response.status_code == 500
            
            data = json.loads(response.data)
            assert data['status'] == 'unhealthy'
            assert 'error' in data


class TestSystemInfoEndpoint:
    """Test cases for system info endpoint"""
    
    def test_system_info(self, client):
        """Test system info endpoint"""
        response = client.get('/api/system/info')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['name'] == 'AI Mobile Automation Framework'
        assert data['version'] == '1.0.0'
        assert 'timestamp' in data


class TestTestExecutionEndpoints:
    """Test cases for test execution endpoints"""
    
    def test_execute_natural_language_test_success(self, client):
        """Test successful natural language test execution"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.execute_natural_language_scenario.return_value = {
                'test_id': 'test-123',
                'test_name': 'Test Scenario',
                'status': 'passed',
                'duration': 10.5,
                'steps_executed': 3,
                'steps_passed': 3,
                'steps_failed': 0
            }
            mock_executor.return_value = mock_instance
            
            test_data = {
                'scenario_text': 'Open app and tap login button',
                'app_config': {
                    'platform': 'android',
                    'app_package': 'com.example.app'
                },
                'device_config': 'android_emulator'
            }
            
            response = client.post('/api/test/execute',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['test_id'] == 'test-123'
            assert data['status'] == 'passed'
    
    def test_execute_natural_language_test_missing_data(self, client):
        """Test natural language test execution with missing data"""
        test_data = {
            'app_config': {
                'platform': 'android',
                'app_package': 'com.example.app'
            }
            # Missing scenario_text
        }
        
        response = client.post('/api/test/execute',
                             data=json.dumps(test_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'scenario_text is required' in data['message']
    
    def test_execute_structured_test_success(self, client):
        """Test successful structured test execution"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.execute_structured_scenario.return_value = {
                'test_id': 'test-456',
                'test_name': 'Structured Test',
                'status': 'passed',
                'duration': 15.2,
                'steps_executed': 5,
                'steps_passed': 5,
                'steps_failed': 0
            }
            mock_executor.return_value = mock_instance
            
            test_data = {
                'name': 'Structured Test',
                'description': 'Test description',
                'steps': [
                    {
                        'action': 'tap',
                        'target': 'login_button',
                        'description': 'Tap login button'
                    }
                ],
                'app_config': {
                    'platform': 'android',
                    'app_package': 'com.example.app'
                }
            }
            
            response = client.post('/api/test/execute-structured',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['test_id'] == 'test-456'
            assert data['status'] == 'passed'
    
    def test_get_test_status_success(self, client):
        """Test successful test status retrieval"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.get_execution_report.return_value = {
                'test_id': 'test-123',
                'status': 'passed',
                'duration': 10.5
            }
            mock_executor.return_value = mock_instance
            
            response = client.get('/api/test/status/test-123')
            assert response.status_code == 200
            
            data = json.loads(response.data)
            assert data['test_id'] == 'test-123'
            assert data['status'] == 'passed'
    
    def test_get_test_status_not_found(self, client):
        """Test test status retrieval for non-existent test"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.get_execution_report.return_value = None
            mock_executor.return_value = mock_instance
            
            response = client.get('/api/test/status/nonexistent')
            assert response.status_code == 404


class TestDeviceEndpoints:
    """Test cases for device endpoints"""
    
    def test_list_devices_success(self, client):
        """Test successful device listing"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.list_devices.return_value = [
                {
                    'session_id': 'session-123',
                    'platform': 'android',
                    'device_name': 'Android Emulator',
                    'status': 'connected'
                }
            ]
            mock_executor.return_value = mock_instance
            
            response = client.get('/api/device/list')
            assert response.status_code == 200
            
            data = json.loads(response.data)
            assert data['count'] == 1
            assert len(data['devices']) == 1
            assert data['devices'][0]['platform'] == 'android'
    
    def test_connect_device_success(self, client):
        """Test successful device connection"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_instance = MagicMock()
            mock_instance.device_manager.connect_device.return_value = 'session-123'
            mock_executor.return_value = mock_instance
            
            device_data = {
                'device_config': 'android_emulator',
                'app_config': {
                    'platform': 'android',
                    'app_package': 'com.example.app'
                }
            }
            
            response = client.post('/api/device/connect',
                                 data=json.dumps(device_data),
                                 content_type='application/json')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['session_id'] == 'session-123'
            assert data['status'] == 'connected'


class TestScenarioEndpoints:
    """Test cases for scenario endpoints"""
    
    def test_parse_scenario_success(self, client):
        """Test successful scenario parsing"""
        scenario_data = {
            'scenario_text': 'Open app and tap login button',
            'app_context': {
                'platform': 'android'
            }
        }
        
        response = client.post('/api/scenario/parse',
                             data=json.dumps(scenario_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == 'Parsed Scenario'
        assert 'steps' in data
    
    def test_parse_scenario_missing_text(self, client):
        """Test scenario parsing with missing text"""
        scenario_data = {
            'app_context': {
                'platform': 'android'
            }
            # Missing scenario_text
        }
        
        response = client.post('/api/scenario/parse',
                             data=json.dumps(scenario_data),
                             content_type='application/json')
        
        assert response.status_code == 400


class TestErrorHandling:
    """Test cases for error handling"""
    
    def test_404_error(self, client):
        """Test 404 error handling"""
        response = client.get('/api/nonexistent')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['error'] == 'Not found'
    
    def test_400_error_no_json(self, client):
        """Test 400 error with no JSON data"""
        response = client.post('/api/test/execute',
                             data='invalid json',
                             content_type='application/json')
        
        assert response.status_code == 400
    
    def test_500_error_handling(self, client):
        """Test 500 error handling"""
        with patch('src.core.test_executor.AITestExecutor') as mock_executor:
            mock_executor.side_effect = Exception("Internal error")
            
            test_data = {
                'scenario_text': 'Test scenario',
                'app_config': {
                    'platform': 'android',
                    'app_package': 'com.example.app'
                }
            }
            
            response = client.post('/api/test/execute',
                                 data=json.dumps(test_data),
                                 content_type='application/json')
            
            assert response.status_code == 500
            data = json.loads(response.data)
            assert 'Test execution failed' in data['message']


if __name__ == '__main__':
    pytest.main([__file__])
