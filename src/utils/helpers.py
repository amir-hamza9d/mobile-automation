"""
Helper utilities for AI Mobile Automation Framework
"""

import uuid
import time
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import base64
from PIL import Image
import cv2
import numpy as np


def generate_test_id() -> str:
    """Generate a unique test ID"""
    return str(uuid.uuid4())


def generate_timestamp() -> str:
    """Generate ISO format timestamp"""
    return datetime.now(timezone.utc).isoformat()


def create_screenshot_filename(test_id: str, step_number: int, 
                             action: str = "", timestamp: str = None) -> str:
    """
    Create a standardized screenshot filename
    
    Args:
        test_id: Test identifier
        step_number: Step number in test
        action: Action being performed
        timestamp: Optional timestamp
        
    Returns:
        Screenshot filename
    """
    if not timestamp:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    action_part = f"_{action}" if action else ""
    return f"{test_id}_step{step_number:03d}{action_part}_{timestamp}.png"


def save_screenshot(image_data: bytes, filepath: str) -> bool:
    """
    Save screenshot data to file
    
    Args:
        image_data: Raw image data
        filepath: Path to save the image
        
    Returns:
        True if successful
    """
    try:
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        return True
    except Exception:
        return False


def encode_image_to_base64(image_path: str) -> str:
    """
    Encode image file to base64 string
    
    Args:
        image_path: Path to image file
        
    Returns:
        Base64 encoded string
    """
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    return base64.b64encode(image_data).decode('utf-8')


def decode_base64_to_image(base64_string: str, output_path: str) -> bool:
    """
    Decode base64 string to image file
    
    Args:
        base64_string: Base64 encoded image data
        output_path: Path to save decoded image
        
    Returns:
        True if successful
    """
    try:
        image_data = base64.b64decode(base64_string)
        
        with open(output_path, 'wb') as f:
            f.write(image_data)
        
        return True
    except Exception:
        return False


def resize_image(image_path: str, max_width: int = 800, max_height: int = 600) -> str:
    """
    Resize image while maintaining aspect ratio
    
    Args:
        image_path: Path to original image
        max_width: Maximum width
        max_height: Maximum height
        
    Returns:
        Path to resized image
    """
    try:
        with Image.open(image_path) as img:
            # Calculate new dimensions
            width, height = img.size
            aspect_ratio = width / height
            
            if width > max_width:
                width = max_width
                height = int(width / aspect_ratio)
            
            if height > max_height:
                height = max_height
                width = int(height * aspect_ratio)
            
            # Resize image
            resized_img = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Save resized image
            resized_path = image_path.replace('.png', '_resized.png')
            resized_img.save(resized_path)
            
            return resized_path
    except Exception:
        return image_path


def calculate_image_similarity(image1_path: str, image2_path: str) -> float:
    """
    Calculate similarity between two images using structural similarity
    
    Args:
        image1_path: Path to first image
        image2_path: Path to second image
        
    Returns:
        Similarity score between 0 and 1
    """
    try:
        # Load images
        img1 = cv2.imread(image1_path, cv2.IMREAD_GRAYSCALE)
        img2 = cv2.imread(image2_path, cv2.IMREAD_GRAYSCALE)
        
        if img1 is None or img2 is None:
            return 0.0
        
        # Resize images to same size
        height, width = min(img1.shape[0], img2.shape[0]), min(img1.shape[1], img2.shape[1])
        img1 = cv2.resize(img1, (width, height))
        img2 = cv2.resize(img2, (width, height))
        
        # Calculate structural similarity
        from skimage.metrics import structural_similarity as ssim
        similarity = ssim(img1, img2)
        
        return max(0.0, similarity)
    except Exception:
        return 0.0


def extract_text_from_image(image_path: str) -> str:
    """
    Extract text from image using OCR
    
    Args:
        image_path: Path to image file
        
    Returns:
        Extracted text
    """
    try:
        import pytesseract
        
        # Load and preprocess image
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply image preprocessing for better OCR
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        
        # Extract text
        text = pytesseract.image_to_string(gray, config='--psm 6')
        
        return text.strip()
    except Exception:
        return ""


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    return filename


def create_file_hash(filepath: str) -> str:
    """
    Create MD5 hash of file contents
    
    Args:
        filepath: Path to file
        
    Returns:
        MD5 hash string
    """
    hash_md5 = hashlib.md5()
    
    try:
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        
        return hash_md5.hexdigest()
    except Exception:
        return ""


def wait_for_condition(condition_func, timeout: float = 10.0, 
                      poll_interval: float = 0.5) -> bool:
    """
    Wait for a condition to become true
    
    Args:
        condition_func: Function that returns True when condition is met
        timeout: Maximum time to wait in seconds
        poll_interval: Time between checks in seconds
        
    Returns:
        True if condition was met, False if timeout
    """
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            if condition_func():
                return True
        except Exception:
            pass
        
        time.sleep(poll_interval)
    
    return False


def deep_merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deep merge two dictionaries
    
    Args:
        dict1: First dictionary
        dict2: Second dictionary (takes precedence)
        
    Returns:
        Merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"
    else:
        hours = int(seconds // 3600)
        remaining_minutes = int((seconds % 3600) // 60)
        remaining_seconds = seconds % 60
        return f"{hours}h {remaining_minutes}m {remaining_seconds:.1f}s"


def validate_json_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> bool:
    """
    Validate data against JSON schema
    
    Args:
        data: Data to validate
        schema: JSON schema
        
    Returns:
        True if valid
    """
    try:
        import jsonschema
        jsonschema.validate(data, schema)
        return True
    except Exception:
        return False
