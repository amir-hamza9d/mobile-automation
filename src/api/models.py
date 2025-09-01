"""
API Data Models for AI Mobile Automation Framework
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import json


@dataclass
class TestStep:
    """Test step data model"""
    step_number: int
    action: str
    target: str
    value: str = ""
    description: str = ""
    expected_result: str = ""
    timeout: int = 10
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TestStep':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class TestScenario:
    """Test scenario data model"""
    name: str
    description: str = ""
    steps: List[TestStep] = None
    app_config: Dict[str, Any] = None
    device_config: str = "android_emulator"
    tags: List[str] = None
    
    def __post_init__(self):
        if self.steps is None:
            self.steps = []
        if self.app_config is None:
            self.app_config = {}
        if self.tags is None:
            self.tags = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'name': self.name,
            'description': self.description,
            'steps': [step.to_dict() for step in self.steps],
            'app_config': self.app_config,
            'device_config': self.device_config,
            'tags': self.tags
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TestScenario':
        """Create from dictionary"""
        steps = [TestStep.from_dict(step_data) for step_data in data.get('steps', [])]
        return cls(
            name=data['name'],
            description=data.get('description', ''),
            steps=steps,
            app_config=data.get('app_config', {}),
            device_config=data.get('device_config', 'android_emulator'),
            tags=data.get('tags', [])
        )


@dataclass
class TestResult:
    """Test execution result data model"""
    test_id: str
    test_name: str
    status: str  # passed, failed, running, cancelled
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: float = 0.0
    steps_executed: int = 0
    steps_passed: int = 0
    steps_failed: int = 0
    error_message: Optional[str] = None
    report_path: Optional[str] = None
    screenshots: List[str] = None
    session_id: Optional[str] = None
    
    def __post_init__(self):
        if self.screenshots is None:
            self.screenshots = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'test_id': self.test_id,
            'test_name': self.test_name,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration': self.duration,
            'steps_executed': self.steps_executed,
            'steps_passed': self.steps_passed,
            'steps_failed': self.steps_failed,
            'error_message': self.error_message,
            'report_path': self.report_path,
            'screenshots': self.screenshots,
            'session_id': self.session_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TestResult':
        """Create from dictionary"""
        start_time = datetime.fromisoformat(data['start_time']) if data.get('start_time') else None
        end_time = datetime.fromisoformat(data['end_time']) if data.get('end_time') else None
        
        return cls(
            test_id=data['test_id'],
            test_name=data['test_name'],
            status=data['status'],
            start_time=start_time,
            end_time=end_time,
            duration=data.get('duration', 0.0),
            steps_executed=data.get('steps_executed', 0),
            steps_passed=data.get('steps_passed', 0),
            steps_failed=data.get('steps_failed', 0),
            error_message=data.get('error_message'),
            report_path=data.get('report_path'),
            screenshots=data.get('screenshots', []),
            session_id=data.get('session_id')
        )


@dataclass
class DeviceInfo:
    """Device information data model"""
    session_id: str
    platform: str
    device_name: str
    platform_version: str
    automation_name: str
    connected_at: datetime
    status: str = "connected"
    current_activity: Optional[str] = None
    current_package: Optional[str] = None
    bundle_id: Optional[str] = None
    device_udid: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'session_id': self.session_id,
            'platform': self.platform,
            'device_name': self.device_name,
            'platform_version': self.platform_version,
            'automation_name': self.automation_name,
            'connected_at': self.connected_at.isoformat() if self.connected_at else None,
            'status': self.status,
            'current_activity': self.current_activity,
            'current_package': self.current_package,
            'bundle_id': self.bundle_id,
            'device_udid': self.device_udid
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DeviceInfo':
        """Create from dictionary"""
        connected_at = datetime.fromisoformat(data['connected_at']) if data.get('connected_at') else None
        
        return cls(
            session_id=data['session_id'],
            platform=data['platform'],
            device_name=data['device_name'],
            platform_version=data['platform_version'],
            automation_name=data['automation_name'],
            connected_at=connected_at,
            status=data.get('status', 'connected'),
            current_activity=data.get('current_activity'),
            current_package=data.get('current_package'),
            bundle_id=data.get('bundle_id'),
            device_udid=data.get('device_udid')
        )


@dataclass
class AppConfig:
    """Application configuration data model"""
    platform: str
    app_package: Optional[str] = None
    app_activity: Optional[str] = None
    bundle_id: Optional[str] = None
    app_path: Optional[str] = None
    app_name: str = ""
    app_version: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AppConfig':
        """Create from dictionary"""
        return cls(**data)
    
    def validate(self) -> bool:
        """Validate app configuration"""
        if self.platform == 'android':
            return bool(self.app_package)
        elif self.platform == 'ios':
            return bool(self.bundle_id)
        return False


@dataclass
class ElementInfo:
    """Element information data model"""
    locator: str
    locator_type: str
    text: str = ""
    location: Dict[str, int] = None
    size: Dict[str, int] = None
    attributes: Dict[str, str] = None
    confidence: float = 1.0
    method: str = "unknown"
    
    def __post_init__(self):
        if self.location is None:
            self.location = {}
        if self.size is None:
            self.size = {}
        if self.attributes is None:
            self.attributes = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ElementInfo':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class APIResponse:
    """Standard API response data model"""
    success: bool
    data: Any = None
    message: str = ""
    error_code: Optional[str] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'success': self.success,
            'data': self.data,
            'message': self.message,
            'error_code': self.error_code,
            'timestamp': self.timestamp.isoformat()
        }
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def success_response(cls, data: Any = None, message: str = "Success") -> 'APIResponse':
        """Create success response"""
        return cls(success=True, data=data, message=message)
    
    @classmethod
    def error_response(cls, message: str, error_code: str = None, data: Any = None) -> 'APIResponse':
        """Create error response"""
        return cls(success=False, message=message, error_code=error_code, data=data)


# Validation functions
def validate_test_scenario(data: Dict[str, Any]) -> List[str]:
    """
    Validate test scenario data
    
    Args:
        data: Test scenario data
        
    Returns:
        List of validation errors
    """
    errors = []
    
    if not data.get('name'):
        errors.append("Test scenario name is required")
    
    if not data.get('steps'):
        errors.append("Test scenario must have at least one step")
    
    if not data.get('app_config'):
        errors.append("App configuration is required")
    
    # Validate steps
    steps = data.get('steps', [])
    for i, step in enumerate(steps):
        if not step.get('action'):
            errors.append(f"Step {i+1}: action is required")
        
        if not step.get('description'):
            errors.append(f"Step {i+1}: description is required")
    
    # Validate app config
    app_config = data.get('app_config', {})
    if app_config:
        platform = app_config.get('platform')
        if not platform:
            errors.append("App platform is required")
        elif platform == 'android' and not app_config.get('app_package'):
            errors.append("Android app package is required")
        elif platform == 'ios' and not app_config.get('bundle_id'):
            errors.append("iOS bundle ID is required")
    
    return errors


def validate_app_config(data: Dict[str, Any]) -> List[str]:
    """
    Validate app configuration data
    
    Args:
        data: App configuration data
        
    Returns:
        List of validation errors
    """
    errors = []
    
    platform = data.get('platform')
    if not platform:
        errors.append("Platform is required")
    elif platform not in ['android', 'ios']:
        errors.append("Platform must be 'android' or 'ios'")
    
    if platform == 'android':
        if not data.get('app_package'):
            errors.append("Android app package is required")
    elif platform == 'ios':
        if not data.get('bundle_id'):
            errors.append("iOS bundle ID is required")
    
    return errors
