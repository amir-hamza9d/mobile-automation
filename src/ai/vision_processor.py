"""
Computer Vision Processor for AI Mobile Automation
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image
import tempfile
import base64
from typing import Dict, List, Optional, Any, Tuple

from src.utils.logger import get_logger
from src.utils.config_manager import ConfigManager
from src.utils.helpers import calculate_image_similarity, extract_text_from_image


class VisionProcessor:
    """Computer vision processing for mobile automation"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize vision processor
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.logger = get_logger("vision_processor")
        
        # Load vision configuration
        self.vision_config = config_manager.get('vision', {})
        self.ocr_engine = self.vision_config.get('ocr_engine', 'tesseract')
        self.confidence_threshold = self.vision_config.get('confidence_threshold', 0.8)
        self.template_threshold = self.vision_config.get('template_matching_threshold', 0.9)
        
        # Initialize OCR
        self._initialize_ocr()
        
    def _initialize_ocr(self):
        """Initialize OCR engine"""
        try:
            if self.ocr_engine == 'tesseract':
                # Test tesseract availability
                pytesseract.get_tesseract_version()
                self.logger.info("Tesseract OCR initialized successfully")
            else:
                self.logger.warning(f"Unsupported OCR engine: {self.ocr_engine}")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize OCR: {str(e)}")
    
    def analyze_screen(self, screenshot_data: bytes) -> Dict[str, Any]:
        """
        Analyze screenshot to extract UI information
        
        Args:
            screenshot_data: Raw screenshot data
            
        Returns:
            Screen analysis results
        """
        try:
            # Save screenshot temporarily
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_file.write(screenshot_data)
                screenshot_path = temp_file.name
            
            # Load image
            image = cv2.imread(screenshot_path)
            if image is None:
                raise ValueError("Failed to load screenshot")
            
            # Perform various analyses
            analysis = {
                'text_elements': self._extract_text_elements(image),
                'ui_elements': self._detect_ui_elements(image),
                'layout_info': self._analyze_layout(image),
                'color_analysis': self._analyze_colors(image),
                'screenshot_path': screenshot_path
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Screen analysis failed: {str(e)}")
            return {}
    
    def find_element_by_image(self, screenshot_data: bytes, 
                            template_image_path: str) -> Optional[Dict[str, Any]]:
        """
        Find element using template matching
        
        Args:
            screenshot_data: Current screenshot data
            template_image_path: Path to template image
            
        Returns:
            Element location and confidence or None
        """
        try:
            # Save screenshot temporarily
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_file.write(screenshot_data)
                screenshot_path = temp_file.name
            
            # Load images
            screenshot = cv2.imread(screenshot_path)
            template = cv2.imread(template_image_path)
            
            if screenshot is None or template is None:
                return None
            
            # Convert to grayscale
            screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            
            # Template matching
            result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= self.template_threshold:
                h, w = template_gray.shape
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                
                return {
                    'found': True,
                    'confidence': float(max_val),
                    'location': {
                        'x': int(max_loc[0]),
                        'y': int(max_loc[1])
                    },
                    'center': {
                        'x': center_x,
                        'y': center_y
                    },
                    'size': {
                        'width': w,
                        'height': h
                    },
                    'bounds': {
                        'left': int(max_loc[0]),
                        'top': int(max_loc[1]),
                        'right': int(max_loc[0] + w),
                        'bottom': int(max_loc[1] + h)
                    }
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Template matching failed: {str(e)}")
            return None
    
    def find_text_in_image(self, screenshot_data: bytes, 
                          target_text: str) -> List[Dict[str, Any]]:
        """
        Find text occurrences in screenshot using OCR
        
        Args:
            screenshot_data: Screenshot data
            target_text: Text to find
            
        Returns:
            List of text locations
        """
        try:
            # Save screenshot temporarily
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_file.write(screenshot_data)
                screenshot_path = temp_file.name
            
            # Extract text with bounding boxes
            text_data = self._extract_text_with_boxes(screenshot_path)
            
            # Find matching text
            matches = []
            target_lower = target_text.lower()
            
            for text_info in text_data:
                text_content = text_info['text'].lower()
                
                if target_lower in text_content:
                    matches.append({
                        'text': text_info['text'],
                        'confidence': text_info['confidence'],
                        'location': text_info['location'],
                        'bounds': text_info['bounds']
                    })
            
            return matches
            
        except Exception as e:
            self.logger.error(f"Text finding failed: {str(e)}")
            return []
    
    def _extract_text_elements(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Extract text elements from image
        
        Args:
            image: OpenCV image
            
        Returns:
            List of text elements
        """
        try:
            # Convert to PIL Image for OCR
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image_rgb)
            
            # Extract text with detailed information
            ocr_data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT)
            
            text_elements = []
            for i in range(len(ocr_data['text'])):
                text = ocr_data['text'][i].strip()
                confidence = int(ocr_data['conf'][i])
                
                if text and confidence > 30:  # Filter low confidence text
                    text_elements.append({
                        'text': text,
                        'confidence': confidence,
                        'location': {
                            'x': ocr_data['left'][i],
                            'y': ocr_data['top'][i]
                        },
                        'size': {
                            'width': ocr_data['width'][i],
                            'height': ocr_data['height'][i]
                        },
                        'bounds': {
                            'left': ocr_data['left'][i],
                            'top': ocr_data['top'][i],
                            'right': ocr_data['left'][i] + ocr_data['width'][i],
                            'bottom': ocr_data['top'][i] + ocr_data['height'][i]
                        }
                    })
            
            return text_elements
            
        except Exception as e:
            self.logger.error(f"Text extraction failed: {str(e)}")
            return []
    
    def _detect_ui_elements(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect UI elements like buttons, text fields, etc.
        
        Args:
            image: OpenCV image
            
        Returns:
            List of detected UI elements
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect rectangles (potential buttons/fields)
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            ui_elements = []
            for contour in contours:
                # Filter by area
                area = cv2.contourArea(contour)
                if 100 < area < 50000:  # Reasonable size for UI elements
                    
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Calculate aspect ratio
                    aspect_ratio = w / h if h > 0 else 0
                    
                    # Classify element type based on shape
                    element_type = 'unknown'
                    if 0.8 <= aspect_ratio <= 1.2 and area < 5000:
                        element_type = 'button'
                    elif aspect_ratio > 2 and h < 100:
                        element_type = 'text_field'
                    elif aspect_ratio > 3:
                        element_type = 'banner'
                    
                    ui_elements.append({
                        'type': element_type,
                        'location': {'x': x, 'y': y},
                        'size': {'width': w, 'height': h},
                        'bounds': {
                            'left': x,
                            'top': y,
                            'right': x + w,
                            'bottom': y + h
                        },
                        'area': area,
                        'aspect_ratio': aspect_ratio
                    })
            
            return ui_elements
            
        except Exception as e:
            self.logger.error(f"UI element detection failed: {str(e)}")
            return []
    
    def _analyze_layout(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze screen layout
        
        Args:
            image: OpenCV image
            
        Returns:
            Layout analysis results
        """
        height, width = image.shape[:2]
        
        return {
            'screen_size': {
                'width': width,
                'height': height
            },
            'regions': {
                'header': {'y': 0, 'height': height // 8},
                'content': {'y': height // 8, 'height': height * 3 // 4},
                'footer': {'y': height * 7 // 8, 'height': height // 8}
            }
        }
    
    def _analyze_colors(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze color distribution in image
        
        Args:
            image: OpenCV image
            
        Returns:
            Color analysis results
        """
        try:
            # Convert to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Calculate dominant colors
            pixels = image_rgb.reshape(-1, 3)
            
            # Simple color analysis
            mean_color = np.mean(pixels, axis=0)
            
            return {
                'mean_color': {
                    'r': int(mean_color[0]),
                    'g': int(mean_color[1]),
                    'b': int(mean_color[2])
                },
                'brightness': float(np.mean(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)))
            }
            
        except Exception as e:
            self.logger.error(f"Color analysis failed: {str(e)}")
            return {}
    
    def _extract_text_with_boxes(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Extract text with bounding box information
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of text elements with locations
        """
        try:
            # Use pytesseract to get detailed text information
            image = Image.open(image_path)
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            text_elements = []
            for i in range(len(ocr_data['text'])):
                text = ocr_data['text'][i].strip()
                confidence = int(ocr_data['conf'][i])
                
                if text and confidence > 30:
                    text_elements.append({
                        'text': text,
                        'confidence': confidence,
                        'location': {
                            'x': ocr_data['left'][i],
                            'y': ocr_data['top'][i]
                        },
                        'bounds': {
                            'left': ocr_data['left'][i],
                            'top': ocr_data['top'][i],
                            'right': ocr_data['left'][i] + ocr_data['width'][i],
                            'bottom': ocr_data['top'][i] + ocr_data['height'][i]
                        }
                    })
            
            return text_elements
            
        except Exception as e:
            self.logger.error(f"Text extraction with boxes failed: {str(e)}")
            return []
    
    def compare_screenshots(self, screenshot1_data: bytes, 
                          screenshot2_data: bytes) -> Dict[str, Any]:
        """
        Compare two screenshots for differences
        
        Args:
            screenshot1_data: First screenshot data
            screenshot2_data: Second screenshot data
            
        Returns:
            Comparison results
        """
        try:
            # Save screenshots temporarily
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp1:
                temp1.write(screenshot1_data)
                path1 = temp1.name
            
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp2:
                temp2.write(screenshot2_data)
                path2 = temp2.name
            
            # Calculate similarity
            similarity = calculate_image_similarity(path1, path2)
            
            return {
                'similarity': similarity,
                'different': similarity < 0.95,
                'change_detected': similarity < 0.8
            }
            
        except Exception as e:
            self.logger.error(f"Screenshot comparison failed: {str(e)}")
            return {'similarity': 0.0, 'different': True, 'change_detected': True}
