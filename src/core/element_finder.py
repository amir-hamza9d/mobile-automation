"""
Smart Element Finder for AI Mobile Automation Framework
Handles intelligent element detection using multiple strategies
"""

import cv2
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from src.utils.logger import get_logger
from src.utils.helpers import calculate_image_similarity, extract_text_from_image
from src.ai.vision_processor import VisionProcessor
from src.ai.decision_engine import DecisionEngine
from src.ai.learning_module import LearningModule


class SmartElementFinder:
    """Advanced element finder with multiple detection strategies"""
    
    def __init__(self, device_manager, config_manager):
        """
        Initialize smart element finder

        Args:
            device_manager: DeviceManager instance
            config_manager: ConfigManager instance
        """
        self.device_manager = device_manager
        self.config_manager = config_manager
        self.logger = get_logger("element_finder")

        # Load configuration
        self.element_config = config_manager.get('element_finding', {})
        self.vision_config = config_manager.get('vision', {})

        self.default_timeout = self.element_config.get('wait_timeout', 10)
        self.confidence_threshold = self.vision_config.get('confidence_threshold', 0.8)
        self.template_threshold = self.vision_config.get('template_matching_threshold', 0.9)

        # Initialize AI components
        self.vision_processor = VisionProcessor(config_manager)
        self.decision_engine = DecisionEngine(config_manager)
        self.learning_module = LearningModule(config_manager)
    
    def find_element_intelligent(self, session_id: str, description: str,
                               context: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Find element using intelligent multi-strategy approach

        Args:
            session_id: Device session ID
            description: Natural language description of element
            context: Additional context information

        Returns:
            Element information dictionary or None
        """
        self.logger.info(f"Finding element: {description}")

        # Get app context for learning
        session_info = self.device_manager.get_session_info(session_id)
        app_package = session_info.get('app_config', {}).get('app_package', 'unknown')

        # Check if we have learned patterns for this element
        learned_locator = self.learning_module.get_best_locator_for_element(app_package, description)
        if learned_locator:
            self.logger.info(f"Using learned locator for '{description}': {learned_locator['locator']}")
            result = self._try_learned_locator(session_id, learned_locator, description)
            if result:
                return result

        # Try different strategies in order of preference
        strategies = [
            self._find_by_traditional_locators,
            self._find_by_ai_description,
            self._find_by_text_content,
            self._find_by_visual_similarity
        ]

        candidates = []
        for strategy in strategies:
            try:
                result = strategy(session_id, description, context)
                if result:
                    candidates.append(result)
            except Exception as e:
                self.logger.debug(f"Strategy {strategy.__name__} failed: {str(e)}")
                continue

        if not candidates:
            self.logger.warning(f"Element not found: {description}")
            return None

        # If multiple candidates, use AI to select the best one
        if len(candidates) > 1:
            selection_context = {
                'intent': context.get('intent', 'unknown') if context else 'unknown',
                'action': context.get('action', 'unknown') if context else 'unknown',
                'target_description': description,
                'screen_context': self._get_screen_context(session_id)
            }

            selected = self.decision_engine.make_element_selection_decision(
                session_id, candidates, selection_context
            )

            if selected:
                # Record successful element mapping for learning
                self._record_successful_mapping(app_package, description, selected)
                return selected

        # Single candidate or fallback to first candidate
        result = candidates[0]
        self._record_successful_mapping(app_package, description, result)
        return result
    
    def find_by_ai_description(self, session_id: str, description: str) -> Optional[Dict[str, Any]]:
        """
        Find element using AI-powered description matching
        
        Args:
            session_id: Device session ID
            description: Natural language description
            
        Returns:
            Element information or None
        """
        try:
            # Get current page source
            driver = self.device_manager.get_driver(session_id)
            page_source = driver.page_source
            
            # Use AI to analyze page source and find matching elements
            # This would integrate with the AI module
            # For now, implement basic text matching
            
            elements = driver.find_elements(By.XPATH, "//*")
            
            for element in elements:
                try:
                    # Check element text
                    element_text = element.text.lower() if element.text else ""
                    
                    # Check element attributes
                    content_desc = element.get_attribute("content-desc") or ""
                    resource_id = element.get_attribute("resource-id") or ""
                    class_name = element.get_attribute("class") or ""
                    
                    # Simple keyword matching (would be replaced with AI)
                    description_lower = description.lower()
                    
                    if (description_lower in element_text or
                        description_lower in content_desc.lower() or
                        any(word in element_text for word in description_lower.split()) or
                        any(word in content_desc.lower() for word in description_lower.split())):
                        
                        return {
                            'element': element,
                            'method': 'ai_description',
                            'confidence': 0.8,
                            'location': element.location,
                            'size': element.size,
                            'text': element_text,
                            'attributes': {
                                'content-desc': content_desc,
                                'resource-id': resource_id,
                                'class': class_name
                            }
                        }
                        
                except Exception:
                    continue
            
            return None
            
        except Exception as e:
            self.logger.error(f"AI description search failed: {str(e)}")
            return None
    
    def find_by_visual_similarity(self, session_id: str, reference_image_path: str) -> Optional[Dict[str, Any]]:
        """
        Find element using visual similarity matching
        
        Args:
            session_id: Device session ID
            reference_image_path: Path to reference image
            
        Returns:
            Element information or None
        """
        try:
            # Take screenshot
            screenshot_data = self.device_manager.take_screenshot(session_id)
            
            # Save screenshot temporarily
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_file.write(screenshot_data)
                screenshot_path = temp_file.name
            
            # Load images
            screenshot = cv2.imread(screenshot_path)
            reference = cv2.imread(reference_image_path)
            
            if screenshot is None or reference is None:
                return None
            
            # Convert to grayscale
            screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            reference_gray = cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY)
            
            # Template matching
            result = cv2.matchTemplate(screenshot_gray, reference_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= self.template_threshold:
                # Calculate element bounds
                h, w = reference_gray.shape
                top_left = max_loc
                bottom_right = (top_left[0] + w, top_left[1] + h)
                center = (top_left[0] + w // 2, top_left[1] + h // 2)
                
                return {
                    'method': 'visual_similarity',
                    'confidence': max_val,
                    'location': {'x': top_left[0], 'y': top_left[1]},
                    'size': {'width': w, 'height': h},
                    'center': {'x': center[0], 'y': center[1]},
                    'bounds': {
                        'top_left': top_left,
                        'bottom_right': bottom_right
                    }
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Visual similarity search failed: {str(e)}")
            return None
    
    def find_by_text_content(self, session_id: str, text: str) -> Optional[Dict[str, Any]]:
        """
        Find element by text content using OCR
        
        Args:
            session_id: Device session ID
            text: Text to search for
            
        Returns:
            Element information or None
        """
        try:
            # Take screenshot
            screenshot_data = self.device_manager.take_screenshot(session_id)
            
            # Save screenshot temporarily
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_file.write(screenshot_data)
                screenshot_path = temp_file.name
            
            # Extract text using OCR
            extracted_text = extract_text_from_image(screenshot_path)
            
            if text.lower() in extracted_text.lower():
                # For now, return basic information
                # In a full implementation, we would locate the exact position
                return {
                    'method': 'text_content',
                    'confidence': 0.7,
                    'found_text': extracted_text,
                    'search_text': text
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Text content search failed: {str(e)}")
            return None
    
    def _find_by_traditional_locators(self, session_id: str, description: str, 
                                    context: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Find element using traditional locator strategies
        
        Args:
            session_id: Device session ID
            description: Element description (may contain locator)
            context: Additional context
            
        Returns:
            Element information or None
        """
        driver = self.device_manager.get_driver(session_id)
        
        # Check if description contains traditional locators
        locator_patterns = {
            'id': lambda x: x.startswith('id:') or 'id=' in x,
            'xpath': lambda x: x.startswith('//') or x.startswith('xpath:'),
            'class': lambda x: x.startswith('class:') or 'class=' in x,
            'accessibility_id': lambda x: x.startswith('accessibility_id:') or 'accessibility-id=' in x
        }
        
        for locator_type, pattern_check in locator_patterns.items():
            if pattern_check(description):
                # Extract locator value
                if ':' in description:
                    locator_value = description.split(':', 1)[1]
                elif '=' in description:
                    locator_value = description.split('=', 1)[1]
                else:
                    locator_value = description
                
                try:
                    element = self._find_element_by_locator(driver, locator_value, locator_type)
                    if element:
                        return {
                            'element': element,
                            'method': f'traditional_{locator_type}',
                            'confidence': 1.0,
                            'location': element.location,
                            'size': element.size,
                            'text': element.text
                        }
                except Exception:
                    continue
        
        return None
    
    def _find_element_by_locator(self, driver, locator: str, locator_type: str):
        """
        Find element using specific locator type
        
        Args:
            driver: WebDriver instance
            locator: Locator string
            locator_type: Type of locator
            
        Returns:
            WebElement or None
        """
        wait = WebDriverWait(driver, self.default_timeout)
        
        try:
            if locator_type == 'id':
                return wait.until(EC.presence_of_element_located((By.ID, locator)))
            elif locator_type == 'xpath':
                return wait.until(EC.presence_of_element_located((By.XPATH, locator)))
            elif locator_type == 'class':
                return wait.until(EC.presence_of_element_located((By.CLASS_NAME, locator)))
            elif locator_type == 'accessibility_id':
                from appium.webdriver.common.appiumby import AppiumBy
                return wait.until(EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, locator)))
            else:
                return None
                
        except TimeoutException:
            return None

    def _try_learned_locator(self, session_id: str, learned_locator: Dict[str, Any],
                           description: str) -> Optional[Dict[str, Any]]:
        """
        Try using a learned locator

        Args:
            session_id: Device session ID
            learned_locator: Learned locator information
            description: Element description

        Returns:
            Element information or None
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            locator = learned_locator['locator']
            locator_type = learned_locator['locator_type']

            element = self._find_element_by_locator(driver, locator, locator_type)
            if element:
                return {
                    'element': element,
                    'method': f'learned_{locator_type}',
                    'confidence': learned_locator['confidence'],
                    'location': element.location,
                    'size': element.size,
                    'text': element.text,
                    'learned': True
                }

            return None

        except Exception as e:
            self.logger.debug(f"Learned locator failed: {str(e)}")
            return None

    def _get_screen_context(self, session_id: str) -> str:
        """
        Get current screen context information

        Args:
            session_id: Device session ID

        Returns:
            Screen context string
        """
        try:
            driver = self.device_manager.get_driver(session_id)
            session_info = self.device_manager.get_session_info(session_id)

            if session_info['platform'] == 'android':
                current_activity = driver.current_activity
                return f"android:{current_activity}"
            elif session_info['platform'] == 'ios':
                # For iOS, we might use bundle ID or other context
                bundle_id = session_info.get('app_config', {}).get('bundle_id', 'unknown')
                return f"ios:{bundle_id}"

            return "unknown"

        except Exception as e:
            self.logger.debug(f"Failed to get screen context: {str(e)}")
            return "unknown"

    def _record_successful_mapping(self, app_package: str, description: str,
                                 element_info: Dict[str, Any]):
        """
        Record successful element mapping for learning

        Args:
            app_package: Application package name
            description: Element description
            element_info: Element information
        """
        try:
            # Extract locator information
            if 'element' in element_info:
                # Traditional element - extract locator from method used
                method = element_info.get('method', 'unknown')
                if method.startswith('traditional_'):
                    locator_type = method.replace('traditional_', '')
                    # For traditional elements, we'd need to reverse-engineer the locator
                    # This is a simplified approach
                    locator = f"reverse_engineered_{locator_type}"
                else:
                    locator_type = method
                    locator = "unknown"
            else:
                # Visual or other method
                locator_type = element_info.get('method', 'unknown')
                locator = str(element_info.get('location', {}))

            confidence = element_info.get('confidence', 1.0)

            self.learning_module.record_element_mapping(
                app_package, description, locator, locator_type, confidence
            )

        except Exception as e:
            self.logger.debug(f"Failed to record element mapping: {str(e)}")

    def find_elements_by_criteria(self, session_id: str,
                                criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find multiple elements matching criteria

        Args:
            session_id: Device session ID
            criteria: Search criteria

        Returns:
            List of matching elements
        """
        try:
            # Take screenshot for analysis
            screenshot_data = self.device_manager.take_screenshot(session_id)

            # Analyze screen using vision processor
            screen_analysis = self.vision_processor.analyze_screen(screenshot_data)

            matching_elements = []

            # Find elements based on criteria
            if 'text' in criteria:
                text_elements = screen_analysis.get('text_elements', [])
                for text_elem in text_elements:
                    if criteria['text'].lower() in text_elem['text'].lower():
                        matching_elements.append({
                            'type': 'text',
                            'text': text_elem['text'],
                            'location': text_elem['location'],
                            'bounds': text_elem['bounds'],
                            'confidence': text_elem['confidence'] / 100.0
                        })

            if 'element_type' in criteria:
                ui_elements = screen_analysis.get('ui_elements', [])
                for ui_elem in ui_elements:
                    if ui_elem['type'] == criteria['element_type']:
                        matching_elements.append({
                            'type': ui_elem['type'],
                            'location': ui_elem['location'],
                            'bounds': ui_elem['bounds'],
                            'area': ui_elem['area']
                        })

            return matching_elements

        except Exception as e:
            self.logger.error(f"Failed to find elements by criteria: {str(e)}")
            return []
