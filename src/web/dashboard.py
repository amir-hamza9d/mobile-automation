"""
Dashboard Backend for AI Mobile Automation Framework
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

from src.core.test_executor import AITestExecutor
from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


class DashboardManager:
    """Manages dashboard data and operations"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize dashboard manager
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("dashboard")
        
        # Dashboard configuration
        self.dashboard_config = config_manager.get('dashboard', {})
        self.refresh_interval = self.dashboard_config.get('refresh_interval', 5)
        self.max_test_history = self.dashboard_config.get('max_test_history', 100)
        
        # Data storage
        self.test_history = []
        self.system_metrics = {}
        self.device_status = {}
        
        # Initialize test executor
        self.test_executor = AITestExecutor()
        
    def get_dashboard_data(self) -> Dict[str, Any]:
        """
        Get complete dashboard data
        
        Returns:
            Dashboard data dictionary
        """
        try:
            # Get system status
            system_status = self.test_executor.get_status()
            
            # Get device list
            devices = self.test_executor.list_devices()
            
            # Get recent test results
            recent_tests = self._get_recent_test_results()
            
            # Calculate statistics
            stats = self._calculate_statistics()
            
            return {
                'system_status': system_status,
                'devices': devices,
                'recent_tests': recent_tests,
                'statistics': stats,
                'refresh_interval': self.refresh_interval,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get dashboard data: {str(e)}")
            return {
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def get_test_statistics(self, days: int = 7) -> Dict[str, Any]:
        """
        Get test execution statistics
        
        Args:
            days: Number of days to include in statistics
            
        Returns:
            Test statistics
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # Filter tests by date (in a real implementation, this would query a database)
            recent_tests = [
                test for test in self.test_history
                if test.get('start_time') and 
                datetime.fromisoformat(test['start_time']) > cutoff_date
            ]
            
            total_tests = len(recent_tests)
            passed_tests = len([t for t in recent_tests if t.get('status') == 'passed'])
            failed_tests = len([t for t in recent_tests if t.get('status') == 'failed'])
            
            success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
            
            # Calculate average duration
            durations = [t.get('duration', 0) for t in recent_tests if t.get('duration')]
            avg_duration = sum(durations) / len(durations) if durations else 0
            
            # Group by day
            daily_stats = {}
            for test in recent_tests:
                if test.get('start_time'):
                    date = datetime.fromisoformat(test['start_time']).date().isoformat()
                    if date not in daily_stats:
                        daily_stats[date] = {'total': 0, 'passed': 0, 'failed': 0}
                    
                    daily_stats[date]['total'] += 1
                    if test.get('status') == 'passed':
                        daily_stats[date]['passed'] += 1
                    elif test.get('status') == 'failed':
                        daily_stats[date]['failed'] += 1
            
            return {
                'period_days': days,
                'total_tests': total_tests,
                'passed_tests': passed_tests,
                'failed_tests': failed_tests,
                'success_rate': round(success_rate, 2),
                'average_duration': round(avg_duration, 2),
                'daily_stats': daily_stats
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get test statistics: {str(e)}")
            return {}
    
    def get_device_metrics(self) -> Dict[str, Any]:
        """
        Get device performance metrics
        
        Returns:
            Device metrics
        """
        try:
            devices = self.test_executor.list_devices()
            
            metrics = {
                'total_devices': len(devices),
                'active_devices': len([d for d in devices if d.get('status') == 'connected']),
                'platforms': {},
                'device_details': []
            }
            
            # Group by platform
            for device in devices:
                platform = device.get('platform', 'unknown')
                if platform not in metrics['platforms']:
                    metrics['platforms'][platform] = 0
                metrics['platforms'][platform] += 1
                
                # Add device details
                metrics['device_details'].append({
                    'session_id': device.get('session_id'),
                    'platform': platform,
                    'device_name': device.get('device_name', 'Unknown'),
                    'status': device.get('status', 'unknown'),
                    'connected_at': device.get('connected_at')
                })
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to get device metrics: {str(e)}")
            return {}
    
    def get_system_health(self) -> Dict[str, Any]:
        """
        Get system health information
        
        Returns:
            System health data
        """
        try:
            status = self.test_executor.get_status()
            
            # Check various system components
            health_checks = {
                'framework': self._check_framework_health(),
                'devices': self._check_device_health(),
                'storage': self._check_storage_health(),
                'ai_services': self._check_ai_services_health()
            }
            
            # Determine overall health
            all_healthy = all(check.get('status') == 'healthy' for check in health_checks.values())
            overall_status = 'healthy' if all_healthy else 'degraded'
            
            return {
                'overall_status': overall_status,
                'framework_status': status,
                'health_checks': health_checks,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get system health: {str(e)}")
            return {
                'overall_status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def add_test_result(self, test_result: Dict[str, Any]):
        """
        Add test result to history
        
        Args:
            test_result: Test result data
        """
        try:
            # Add timestamp if not present
            if 'start_time' not in test_result:
                test_result['start_time'] = datetime.now().isoformat()
            
            # Add to history
            self.test_history.insert(0, test_result)
            
            # Limit history size
            if len(self.test_history) > self.max_test_history:
                self.test_history = self.test_history[:self.max_test_history]
            
            self.logger.debug(f"Added test result to history: {test_result.get('test_id')}")
            
        except Exception as e:
            self.logger.error(f"Failed to add test result: {str(e)}")
    
    def _get_recent_test_results(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent test results
        
        Args:
            limit: Maximum number of results to return
            
        Returns:
            List of recent test results
        """
        return self.test_history[:limit]
    
    def _calculate_statistics(self) -> Dict[str, Any]:
        """
        Calculate various statistics
        
        Returns:
            Statistics dictionary
        """
        try:
            total_tests = len(self.test_history)
            
            if total_tests == 0:
                return {
                    'total_tests': 0,
                    'success_rate': 0,
                    'average_duration': 0,
                    'tests_today': 0
                }
            
            # Calculate success rate
            passed_tests = len([t for t in self.test_history if t.get('status') == 'passed'])
            success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
            
            # Calculate average duration
            durations = [t.get('duration', 0) for t in self.test_history if t.get('duration')]
            avg_duration = sum(durations) / len(durations) if durations else 0
            
            # Count tests today
            today = datetime.now().date()
            tests_today = len([
                t for t in self.test_history
                if t.get('start_time') and 
                datetime.fromisoformat(t['start_time']).date() == today
            ])
            
            return {
                'total_tests': total_tests,
                'success_rate': round(success_rate, 2),
                'average_duration': round(avg_duration, 2),
                'tests_today': tests_today
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate statistics: {str(e)}")
            return {}
    
    def _check_framework_health(self) -> Dict[str, Any]:
        """Check framework health"""
        try:
            status = self.test_executor.get_status()
            return {
                'status': 'healthy' if status.get('status') == 'running' else 'unhealthy',
                'details': status
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e)
            }
    
    def _check_device_health(self) -> Dict[str, Any]:
        """Check device connectivity health"""
        try:
            devices = self.test_executor.list_devices()
            active_devices = len([d for d in devices if d.get('status') == 'connected'])
            
            return {
                'status': 'healthy' if active_devices > 0 else 'warning',
                'active_devices': active_devices,
                'total_devices': len(devices)
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e)
            }
    
    def _check_storage_health(self) -> Dict[str, Any]:
        """Check storage health"""
        try:
            # Check if required directories exist and are writable
            required_dirs = ['logs', 'reports', 'screenshots', 'data']
            
            for dir_name in required_dirs:
                dir_path = Path(dir_name)
                if not dir_path.exists():
                    dir_path.mkdir(parents=True, exist_ok=True)
            
            return {
                'status': 'healthy',
                'directories': required_dirs
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e)
            }
    
    def _check_ai_services_health(self) -> Dict[str, Any]:
        """Check AI services health"""
        try:
            # Check if AI configuration is valid
            ai_config = self.config_manager.get('ai', {})
            provider = ai_config.get('provider', 'none')
            
            if provider == 'openai':
                api_key = ai_config.get('openai', {}).get('api_key')
                if api_key:
                    return {
                        'status': 'healthy',
                        'provider': provider,
                        'configured': True
                    }
                else:
                    return {
                        'status': 'warning',
                        'provider': provider,
                        'configured': False,
                        'message': 'API key not configured'
                    }
            else:
                return {
                    'status': 'warning',
                    'provider': provider,
                    'message': 'AI services not configured'
                }
                
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e)
            }
