"""
Device Manager for AI Mobile Automation Framework
Handles device connections, capabilities, and session management
"""

import time
from typing import Dict, List, Optional, Any
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from selenium.common.exceptions import WebDriverException

from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager


class DeviceManager:
    """Manages mobile device connections and sessions"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize device manager
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("device_manager")
        self.active_sessions = {}
        self.device_configs = {}
        
        # Load Appium server configuration
        self.appium_config = config_manager.get('appium', {})
        self.appium_host = self.appium_config.get('host', 'localhost')
        self.appium_port = self.appium_config.get('port', 4723)
        self.command_timeout = self.appium_config.get('command_timeout', 60)
        self.new_command_timeout = self.appium_config.get('new_command_timeout', 300)
    
    def connect_device(self, device_config_name: str, app_config: Dict[str, Any] = None) -> str:
        """
        Connect to a mobile device
        
        Args:
            device_config_name: Name of device configuration
            app_config: Optional app-specific configuration
            
        Returns:
            Session ID for the connected device
        """
        try:
            # Load device configuration
            device_config = self.config_manager.load_device_config(device_config_name)
            self.logger.info(f"Connecting to device: {device_config_name}")
            
            # Prepare capabilities
            capabilities = self._prepare_capabilities(device_config, app_config)
            
            # Create Appium driver
            appium_server_url = f"http://{self.appium_host}:{self.appium_port}"
            
            platform = device_config.get('device_info', {}).get('platform', '').lower()
            
            if platform == 'android':
                options = UiAutomator2Options()
                options.load_capabilities(capabilities)
                driver = webdriver.Remote(appium_server_url, options=options)
            elif platform == 'ios':
                options = XCUITestOptions()
                options.load_capabilities(capabilities)
                driver = webdriver.Remote(appium_server_url, options=options)
            else:
                raise ValueError(f"Unsupported platform: {platform}")
            
            # Store session information
            session_id = driver.session_id
            self.active_sessions[session_id] = {
                'driver': driver,
                'device_config': device_config,
                'app_config': app_config or {},
                'platform': platform,
                'connected_at': time.time()
            }
            
            self.logger.info(f"Device connected successfully. Session ID: {session_id}")
            return session_id
            
        except Exception as e:
            self.logger.error(f"Failed to connect to device {device_config_name}: {str(e)}")
            raise
    
    def disconnect_device(self, session_id: str) -> bool:
        """
        Disconnect from a mobile device
        
        Args:
            session_id: Session ID of the device to disconnect
            
        Returns:
            True if disconnected successfully
        """
        try:
            if session_id not in self.active_sessions:
                self.logger.warning(f"Session not found: {session_id}")
                return False
            
            session_info = self.active_sessions[session_id]
            driver = session_info['driver']
            
            # Quit the driver
            driver.quit()
            
            # Remove from active sessions
            del self.active_sessions[session_id]
            
            self.logger.info(f"Device disconnected successfully. Session ID: {session_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to disconnect device {session_id}: {str(e)}")
            return False
    
    def get_driver(self, session_id: str):
        """
        Get Appium driver for a session
        
        Args:
            session_id: Session ID
            
        Returns:
            Appium WebDriver instance
        """
        if session_id not in self.active_sessions:
            raise ValueError(f"Session not found: {session_id}")
        
        return self.active_sessions[session_id]['driver']
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """
        Get session information
        
        Args:
            session_id: Session ID
            
        Returns:
            Session information dictionary
        """
        if session_id not in self.active_sessions:
            raise ValueError(f"Session not found: {session_id}")
        
        session_info = self.active_sessions[session_id].copy()
        # Remove driver object for serialization
        session_info.pop('driver', None)
        
        return session_info
    
    def list_active_sessions(self) -> List[Dict[str, Any]]:
        """
        List all active device sessions
        
        Returns:
            List of session information dictionaries
        """
        sessions = []
        
        for session_id, session_info in self.active_sessions.items():
            info = session_info.copy()
            info['session_id'] = session_id
            info.pop('driver', None)  # Remove driver object
            sessions.append(info)
        
        return sessions
    
    def is_session_active(self, session_id: str) -> bool:
        """
        Check if a session is active
        
        Args:
            session_id: Session ID to check
            
        Returns:
            True if session is active
        """
        if session_id not in self.active_sessions:
            return False
        
        try:
            # Try to get current activity to verify connection
            driver = self.active_sessions[session_id]['driver']
            driver.current_activity
            return True
        except Exception:
            # Session is no longer valid, remove it
            self.active_sessions.pop(session_id, None)
            return False
    
    def cleanup_inactive_sessions(self):
        """Clean up inactive or stale sessions"""
        inactive_sessions = []
        
        for session_id in list(self.active_sessions.keys()):
            if not self.is_session_active(session_id):
                inactive_sessions.append(session_id)
        
        for session_id in inactive_sessions:
            self.logger.info(f"Cleaning up inactive session: {session_id}")
            self.disconnect_device(session_id)
    
    def _prepare_capabilities(self, device_config: Dict[str, Any], 
                            app_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Prepare Appium capabilities from device and app configuration
        
        Args:
            device_config: Device configuration
            app_config: App configuration
            
        Returns:
            Capabilities dictionary
        """
        capabilities = device_config.get('capabilities', {}).copy()
        
        # Add command timeouts
        capabilities['newCommandTimeout'] = self.new_command_timeout
        
        # Add app-specific capabilities if provided
        if app_config:
            if 'app_package' in app_config:
                capabilities['appPackage'] = app_config['app_package']
            
            if 'app_activity' in app_config:
                capabilities['appActivity'] = app_config['app_activity']
            
            if 'bundle_id' in app_config:
                capabilities['bundleId'] = app_config['bundle_id']
            
            if 'app_path' in app_config:
                capabilities['app'] = app_config['app_path']
        
        return capabilities
    
    def take_screenshot(self, session_id: str) -> bytes:
        """
        Take screenshot of current screen
        
        Args:
            session_id: Session ID
            
        Returns:
            Screenshot data as bytes
        """
        driver = self.get_driver(session_id)
        return driver.get_screenshot_as_png()
    
    def get_page_source(self, session_id: str) -> str:
        """
        Get current page source/UI hierarchy
        
        Args:
            session_id: Session ID
            
        Returns:
            Page source as XML string
        """
        driver = self.get_driver(session_id)
        return driver.page_source
    
    def get_device_info(self, session_id: str) -> Dict[str, Any]:
        """
        Get device information
        
        Args:
            session_id: Session ID
            
        Returns:
            Device information dictionary
        """
        driver = self.get_driver(session_id)
        session_info = self.active_sessions[session_id]
        
        device_info = {
            'platform': session_info['platform'],
            'device_name': driver.capabilities.get('deviceName'),
            'platform_version': driver.capabilities.get('platformVersion'),
            'automation_name': driver.capabilities.get('automationName'),
            'session_id': session_id
        }
        
        # Add platform-specific information
        if session_info['platform'] == 'android':
            device_info.update({
                'current_activity': driver.current_activity,
                'current_package': driver.current_package,
                'device_udid': driver.capabilities.get('udid')
            })
        elif session_info['platform'] == 'ios':
            device_info.update({
                'bundle_id': driver.capabilities.get('bundleId'),
                'device_udid': driver.capabilities.get('udid')
            })
        
        return device_info
