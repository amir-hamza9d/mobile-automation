"""
Action Engine for AI Mobile Automation Framework
Handles mobile device interactions and actions
"""

import time
from typing import Dict, List, Optional, Any, Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.common.action_chains import ActionChains

from src.utils.logger import get_logger
from src.utils.helpers import wait_for_condition


class ActionEngine:
    """Handles mobile device actions and interactions"""
    
    def __init__(self, device_manager, config_manager):
        """
        Initialize action engine
        
        Args:
            device_manager: DeviceManager instance
            config_manager: ConfigManager instance
        """
        self.device_manager = device_manager
        self.config_manager = config_manager
        self.logger = get_logger("action_engine")
        
        # Load action configuration
        self.action_config = config_manager.get('element_finding', {})
        self.default_timeout = self.action_config.get('wait_timeout', 10)
        self.poll_frequency = self.action_config.get('poll_frequency', 0.5)
        self.implicit_wait = self.action_config.get('implicit_wait', 5)
    
    def tap(self, session_id: str, element_locator: str, locator_type: str = "auto") -> bool:
        """
        Tap on an element
        
        Args:
            session_id: Device session ID
            element_locator: Element locator string
            locator_type: Type of locator (id, xpath, etc.)
            
        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            element = self._find_element(driver, element_locator, locator_type)
            
            if element:
                element.click()
                self.logger.info(f"Tapped element: {element_locator}")
                return True
            else:
                self.logger.error(f"Element not found for tap: {element_locator}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to tap element {element_locator}: {str(e)}")
            return False
    
    def tap_coordinates(self, session_id: str, x: int, y: int) -> bool:
        """
        Tap at specific coordinates
        
        Args:
            session_id: Device session ID
            x: X coordinate
            y: Y coordinate
            
        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            
            # Use ActionChains for coordinate-based tap
            actions = ActionChains(driver)
            actions.w3c_actions.pointer_action.move_to_location(x, y)
            actions.w3c_actions.pointer_action.click()
            actions.perform()
            
            self.logger.info(f"Tapped coordinates: ({x}, {y})")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to tap coordinates ({x}, {y}): {str(e)}")
            return False
    
    def input_text(self, session_id: str, element_locator: str, text: str, 
                   locator_type: str = "auto", clear_first: bool = True) -> bool:
        """
        Input text into an element
        
        Args:
            session_id: Device session ID
            element_locator: Element locator string
            text: Text to input
            locator_type: Type of locator
            clear_first: Whether to clear existing text first
            
        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            element = self._find_element(driver, element_locator, locator_type)
            
            if element:
                if clear_first:
                    element.clear()
                
                element.send_keys(text)
                self.logger.info(f"Input text '{text}' into element: {element_locator}")
                return True
            else:
                self.logger.error(f"Element not found for text input: {element_locator}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to input text into {element_locator}: {str(e)}")
            return False
    
    def swipe(self, session_id: str, start_x: int, start_y: int, 
              end_x: int, end_y: int, duration: int = 1000) -> bool:
        """
        Perform swipe gesture
        
        Args:
            session_id: Device session ID
            start_x: Starting X coordinate
            start_y: Starting Y coordinate
            end_x: Ending X coordinate
            end_y: Ending Y coordinate
            duration: Swipe duration in milliseconds
            
        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            
            # Use ActionChains for swipe
            actions = ActionChains(driver)
            actions.w3c_actions.pointer_action.move_to_location(start_x, start_y)
            actions.w3c_actions.pointer_action.pointer_down()
            actions.w3c_actions.pointer_action.pause(duration / 1000)  # Convert ms to seconds
            actions.w3c_actions.pointer_action.move_to_location(end_x, end_y)
            actions.w3c_actions.pointer_action.pointer_up()
            actions.perform()
            
            self.logger.info(f"Swiped from ({start_x}, {start_y}) to ({end_x}, {end_y})")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to swipe: {str(e)}")
            return False
    
    def scroll(self, session_id: str, direction: str = "down", distance: str = "medium") -> bool:
        """
        Scroll in a direction
        
        Args:
            session_id: Device session ID
            direction: Scroll direction (up, down, left, right)
            distance: Scroll distance (short, medium, long)
            
        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            
            # Get screen size
            screen_size = driver.get_window_size()
            width = screen_size['width']
            height = screen_size['height']
            
            # Calculate scroll parameters
            center_x = width // 2
            center_y = height // 2
            
            distance_map = {
                'short': 0.2,
                'medium': 0.4,
                'long': 0.6
            }
            
            scroll_distance = distance_map.get(distance, 0.4)
            
            if direction == "down":
                start_y = int(height * (0.5 + scroll_distance / 2))
                end_y = int(height * (0.5 - scroll_distance / 2))
                return self.swipe(session_id, center_x, start_y, center_x, end_y)
            
            elif direction == "up":
                start_y = int(height * (0.5 - scroll_distance / 2))
                end_y = int(height * (0.5 + scroll_distance / 2))
                return self.swipe(session_id, center_x, start_y, center_x, end_y)
            
            elif direction == "left":
                start_x = int(width * (0.5 + scroll_distance / 2))
                end_x = int(width * (0.5 - scroll_distance / 2))
                return self.swipe(session_id, start_x, center_y, end_x, center_y)
            
            elif direction == "right":
                start_x = int(width * (0.5 - scroll_distance / 2))
                end_x = int(width * (0.5 + scroll_distance / 2))
                return self.swipe(session_id, start_x, center_y, end_x, center_y)
            
            else:
                self.logger.error(f"Invalid scroll direction: {direction}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to scroll {direction}: {str(e)}")
            return False

    def long_press(self, session_id: str, element_locator: str,
                   locator_type: str = "auto", duration: int = 2000) -> bool:
        """
        Perform long press on an element

        Args:
            session_id: Device session ID
            element_locator: Element locator string
            locator_type: Type of locator
            duration: Press duration in milliseconds

        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            element = self._find_element(driver, element_locator, locator_type)

            if element:
                actions = ActionChains(driver)
                actions.click_and_hold(element).pause(duration / 1000).release().perform()

                self.logger.info(f"Long pressed element: {element_locator}")
                return True
            else:
                self.logger.error(f"Element not found for long press: {element_locator}")
                return False

        except Exception as e:
            self.logger.error(f"Failed to long press element {element_locator}: {str(e)}")
            return False

    def wait_for_element(self, session_id: str, element_locator: str,
                        locator_type: str = "auto", timeout: int = None) -> bool:
        """
        Wait for an element to be present

        Args:
            session_id: Device session ID
            element_locator: Element locator string
            locator_type: Type of locator
            timeout: Wait timeout in seconds

        Returns:
            True if element is found within timeout
        """
        timeout = timeout or self.default_timeout

        try:
            driver = self.device_manager.get_driver(session_id)

            def element_exists():
                return self._find_element(driver, element_locator, locator_type) is not None

            result = wait_for_condition(element_exists, timeout, self.poll_frequency)

            if result:
                self.logger.info(f"Element found: {element_locator}")
            else:
                self.logger.warning(f"Element not found within {timeout}s: {element_locator}")

            return result

        except Exception as e:
            self.logger.error(f"Error waiting for element {element_locator}: {str(e)}")
            return False

    def get_element_text(self, session_id: str, element_locator: str,
                        locator_type: str = "auto") -> Optional[str]:
        """
        Get text content of an element

        Args:
            session_id: Device session ID
            element_locator: Element locator string
            locator_type: Type of locator

        Returns:
            Element text or None if not found
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            element = self._find_element(driver, element_locator, locator_type)

            if element:
                text = element.text
                self.logger.info(f"Got text '{text}' from element: {element_locator}")
                return text
            else:
                self.logger.error(f"Element not found for text retrieval: {element_locator}")
                return None

        except Exception as e:
            self.logger.error(f"Failed to get text from element {element_locator}: {str(e)}")
            return None

    def get_element_attribute(self, session_id: str, element_locator: str,
                             attribute_name: str, locator_type: str = "auto") -> Optional[str]:
        """
        Get attribute value of an element

        Args:
            session_id: Device session ID
            element_locator: Element locator string
            attribute_name: Name of the attribute
            locator_type: Type of locator

        Returns:
            Attribute value or None if not found
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            element = self._find_element(driver, element_locator, locator_type)

            if element:
                value = element.get_attribute(attribute_name)
                self.logger.info(f"Got attribute '{attribute_name}' = '{value}' from element: {element_locator}")
                return value
            else:
                self.logger.error(f"Element not found for attribute retrieval: {element_locator}")
                return None

        except Exception as e:
            self.logger.error(f"Failed to get attribute from element {element_locator}: {str(e)}")
            return None

    def is_element_displayed(self, session_id: str, element_locator: str,
                           locator_type: str = "auto") -> bool:
        """
        Check if an element is displayed

        Args:
            session_id: Device session ID
            element_locator: Element locator string
            locator_type: Type of locator

        Returns:
            True if element is displayed
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            element = self._find_element(driver, element_locator, locator_type)

            if element:
                is_displayed = element.is_displayed()
                self.logger.info(f"Element {element_locator} displayed: {is_displayed}")
                return is_displayed
            else:
                return False

        except Exception as e:
            self.logger.error(f"Failed to check if element is displayed {element_locator}: {str(e)}")
            return False

    def _find_element(self, driver, element_locator: str, locator_type: str = "auto"):
        """
        Find element using various strategies

        Args:
            driver: Appium WebDriver instance
            element_locator: Element locator string
            locator_type: Type of locator or "auto" for automatic detection

        Returns:
            WebElement or None if not found
        """
        if locator_type == "auto":
            # Try different locator strategies in order
            strategies = self.action_config.get('strategies', [
                'id', 'accessibility_id', 'xpath', 'class_name'
            ])
        else:
            strategies = [locator_type]

        for strategy in strategies:
            try:
                element = self._find_element_by_strategy(driver, element_locator, strategy)
                if element:
                    return element
            except Exception:
                continue

        return None

    def _find_element_by_strategy(self, driver, locator: str, strategy: str):
        """
        Find element using specific strategy

        Args:
            driver: Appium WebDriver instance
            locator: Element locator string
            strategy: Locator strategy

        Returns:
            WebElement or None
        """
        wait = WebDriverWait(driver, self.default_timeout)

        try:
            if strategy == "id":
                return wait.until(EC.presence_of_element_located((By.ID, locator)))

            elif strategy == "accessibility_id":
                from appium.webdriver.common.appiumby import AppiumBy
                return wait.until(EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, locator)))

            elif strategy == "xpath":
                return wait.until(EC.presence_of_element_located((By.XPATH, locator)))

            elif strategy == "class_name":
                return wait.until(EC.presence_of_element_located((By.CLASS_NAME, locator)))

            elif strategy == "android_uiautomator":
                from appium.webdriver.common.appiumby import AppiumBy
                return wait.until(EC.presence_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, locator)))

            elif strategy == "ios_predicate":
                from appium.webdriver.common.appiumby import AppiumBy
                return wait.until(EC.presence_of_element_located((AppiumBy.IOS_PREDICATE, locator)))

            elif strategy == "ios_class_chain":
                from appium.webdriver.common.appiumby import AppiumBy
                return wait.until(EC.presence_of_element_located((AppiumBy.IOS_CLASS_CHAIN, locator)))

            else:
                self.logger.warning(f"Unknown locator strategy: {strategy}")
                return None

        except TimeoutException:
            return None
        except Exception as e:
            self.logger.debug(f"Strategy {strategy} failed for locator {locator}: {str(e)}")
            return None

    def launch_app(self, session_id: str, app_config: Dict[str, Any]) -> bool:
        """
        Launch an application

        Args:
            session_id: Device session ID
            app_config: Application configuration

        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            session_info = self.device_manager.get_session_info(session_id)
            platform = session_info['platform']

            if platform == 'android':
                if 'app_package' in app_config and 'app_activity' in app_config:
                    driver.start_activity(app_config['app_package'], app_config['app_activity'])
                    self.logger.info(f"Launched Android app: {app_config['app_package']}")
                    return True

            elif platform == 'ios':
                if 'bundle_id' in app_config:
                    driver.activate_app(app_config['bundle_id'])
                    self.logger.info(f"Launched iOS app: {app_config['bundle_id']}")
                    return True

            self.logger.error(f"Insufficient app configuration for platform {platform}")
            return False

        except Exception as e:
            self.logger.error(f"Failed to launch app: {str(e)}")
            return False

    def close_app(self, session_id: str) -> bool:
        """
        Close the current application

        Args:
            session_id: Device session ID

        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            driver.close_app()

            self.logger.info("Application closed")
            return True

        except Exception as e:
            self.logger.error(f"Failed to close app: {str(e)}")
            return False

    def go_back(self, session_id: str) -> bool:
        """
        Navigate back (Android back button or iOS navigation)

        Args:
            session_id: Device session ID

        Returns:
            True if successful
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            driver.back()

            self.logger.info("Navigated back")
            return True

        except Exception as e:
            self.logger.error(f"Failed to go back: {str(e)}")
            return False
