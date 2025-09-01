"""
Logging utilities for AI Mobile Automation Framework
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import structlog
import colorlog


def setup_logging(config: Dict[str, Any], log_level: int = logging.INFO):
    """
    Setup structured logging for the framework
    
    Args:
        config: Framework configuration
        log_level: Logging level
    """
    logging_config = config.get('logging', {})
    
    # Create logs directory if it doesn't exist
    log_file_path = Path(logging_config.get('file_path', './logs/automation.log'))
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure standard logging
    log_format = logging_config.get('format', 
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Setup file handler with rotation
    max_file_size = logging_config.get('max_file_size', '10MB')
    backup_count = logging_config.get('backup_count', 5)
    
    # Convert size string to bytes
    size_bytes = _parse_size(max_file_size)
    
    file_handler = logging.handlers.RotatingFileHandler(
        log_file_path,
        maxBytes=size_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(logging.Formatter(log_format))
    
    # Setup console handler with colors
    console_output = logging_config.get('console_output', True)
    if console_output:
        console_handler = colorlog.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        
        color_formatter = colorlog.ColoredFormatter(
            '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
        console_handler.setFormatter(color_formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    
    if console_output:
        root_logger.addHandler(console_handler)
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def _parse_size(size_str: str) -> int:
    """
    Parse size string to bytes
    
    Args:
        size_str: Size string like '10MB', '1GB', etc.
        
    Returns:
        Size in bytes
    """
    size_str = size_str.upper().strip()
    
    if size_str.endswith('KB'):
        return int(size_str[:-2]) * 1024
    elif size_str.endswith('MB'):
        return int(size_str[:-2]) * 1024 * 1024
    elif size_str.endswith('GB'):
        return int(size_str[:-2]) * 1024 * 1024 * 1024
    else:
        # Assume bytes
        return int(size_str)


class TestLogger:
    """Specialized logger for test execution"""
    
    def __init__(self, test_id: str, test_name: str):
        """
        Initialize test logger
        
        Args:
            test_id: Unique test identifier
            test_name: Human-readable test name
        """
        self.test_id = test_id
        self.test_name = test_name
        self.logger = structlog.get_logger("test_execution")
        self.step_counter = 0
        
        # Create test-specific log file
        test_log_path = Path(f"logs/tests/{test_id}.log")
        test_log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Setup test-specific file handler
        self.test_handler = logging.FileHandler(test_log_path, encoding='utf-8')
        self.test_handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        self.test_handler.setFormatter(formatter)
        
        # Add handler to logger
        logging.getLogger().addHandler(self.test_handler)
    
    def log_step(self, action: str, target: str, description: str, 
                 screenshot_path: Optional[str] = None, **kwargs):
        """
        Log a test step
        
        Args:
            action: Action being performed
            target: Target element or object
            description: Human-readable description
            screenshot_path: Path to screenshot if taken
            **kwargs: Additional context data
        """
        self.step_counter += 1
        
        step_data = {
            'test_id': self.test_id,
            'test_name': self.test_name,
            'step_number': self.step_counter,
            'action': action,
            'target': target,
            'description': description,
            'screenshot_path': screenshot_path,
            **kwargs
        }
        
        self.logger.info("Test step executed", **step_data)
    
    def log_error(self, error: Exception, context: Dict[str, Any] = None):
        """
        Log test error
        
        Args:
            error: Exception that occurred
            context: Additional context information
        """
        error_data = {
            'test_id': self.test_id,
            'test_name': self.test_name,
            'step_number': self.step_counter,
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context or {}
        }
        
        self.logger.error("Test step failed", **error_data, exc_info=True)
    
    def log_assertion(self, assertion_type: str, expected: Any, actual: Any, 
                     passed: bool, description: str = ""):
        """
        Log test assertion
        
        Args:
            assertion_type: Type of assertion (equals, contains, etc.)
            expected: Expected value
            actual: Actual value
            passed: Whether assertion passed
            description: Description of assertion
        """
        assertion_data = {
            'test_id': self.test_id,
            'test_name': self.test_name,
            'step_number': self.step_counter,
            'assertion_type': assertion_type,
            'expected': expected,
            'actual': actual,
            'passed': passed,
            'description': description
        }
        
        if passed:
            self.logger.info("Assertion passed", **assertion_data)
        else:
            self.logger.error("Assertion failed", **assertion_data)
    
    def close(self):
        """Close test logger and cleanup"""
        if hasattr(self, 'test_handler'):
            logging.getLogger().removeHandler(self.test_handler)
            self.test_handler.close()


def get_logger(name: str) -> structlog.BoundLogger:
    """
    Get a structured logger instance
    
    Args:
        name: Logger name
        
    Returns:
        Structured logger instance
    """
    return structlog.get_logger(name)
