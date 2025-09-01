# AI Mobile Automation Framework - API Reference

## Overview

The AI Mobile Automation Framework provides a comprehensive REST API for executing mobile automation tests using natural language or structured scenarios. The API supports both Android and iOS platforms and includes AI-powered element detection and decision making.

## Base URL

```
http://localhost:5000/api
```

## Authentication

Currently, the API does not require authentication. This may be added in future versions.

## Content Type

All API requests should use `application/json` content type.

## Response Format

All API responses follow a consistent format:

```json
{
  "success": true,
  "data": {},
  "message": "Success",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

For errors:

```json
{
  "success": false,
  "error": "Error type",
  "message": "Error description",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Endpoints

### System Endpoints

#### Health Check
Check the health status of the framework.

```http
GET /api/system/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "framework_status": {
    "framework_version": "1.0.0",
    "status": "running",
    "active_sessions": 1,
    "active_tests": 0
  }
}
```

#### System Information
Get basic system information.

```http
GET /api/system/info
```

**Response:**
```json
{
  "name": "AI Mobile Automation Framework",
  "version": "1.0.0",
  "api_version": "1.0",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Test Execution Endpoints

#### Execute Natural Language Test
Execute a test scenario described in natural language.

```http
POST /api/test/execute
```

**Request Body:**
```json
{
  "scenario_text": "Open calculator app, add 5 plus 3, verify result is 8",
  "app_config": {
    "platform": "android",
    "app_package": "com.android.calculator2"
  },
  "device_config": "android_emulator"
}
```

**Response:**
```json
{
  "test_id": "550e8400-e29b-41d4-a716-446655440000",
  "test_name": "Natural Language Test - 20240101_120000",
  "status": "passed",
  "duration": 15.5,
  "steps_executed": 5,
  "steps_passed": 5,
  "steps_failed": 0,
  "report_path": "./reports/550e8400-e29b-41d4-a716-446655440000_report.html",
  "screenshots": [
    "./screenshots/550e8400-e29b-41d4-a716-446655440000/step001_tap_20240101_120001.png"
  ]
}
```

#### Execute Structured Test
Execute a test scenario with structured steps.

```http
POST /api/test/execute-structured
```

**Request Body:**
```json
{
  "name": "Calculator Addition Test",
  "description": "Test basic addition in calculator app",
  "steps": [
    {
      "action": "launch_app",
      "description": "Launch calculator app"
    },
    {
      "action": "tap",
      "target": "digit_5",
      "description": "Tap number 5"
    },
    {
      "action": "tap",
      "target": "op_add",
      "description": "Tap plus operator"
    },
    {
      "action": "tap",
      "target": "digit_3",
      "description": "Tap number 3"
    },
    {
      "action": "tap",
      "target": "eq",
      "description": "Tap equals"
    },
    {
      "action": "verify_text",
      "target": "result",
      "expected": "8",
      "description": "Verify result is 8"
    }
  ],
  "app_config": {
    "platform": "android",
    "app_package": "com.android.calculator2"
  },
  "device_config": "android_emulator"
}
```

**Response:** Same format as natural language test execution.

#### Get Test Status
Get the status and results of a test execution.

```http
GET /api/test/status/{test_id}
```

**Response:**
```json
{
  "test_id": "550e8400-e29b-41d4-a716-446655440000",
  "test_name": "Calculator Addition Test",
  "status": "passed",
  "duration": 15.5,
  "steps_executed": 6,
  "steps_passed": 6,
  "steps_failed": 0,
  "error_message": null,
  "report_path": "./reports/550e8400-e29b-41d4-a716-446655440000_report.html",
  "screenshots": [
    "./screenshots/550e8400-e29b-41d4-a716-446655440000/step001_launch_app_20240101_120001.png",
    "./screenshots/550e8400-e29b-41d4-a716-446655440000/step002_tap_20240101_120002.png"
  ]
}
```

#### Get Test Report
Download the detailed test report.

```http
GET /api/test/report/{test_id}
```

**Response:** HTML file download or JSON report data.

### Device Management Endpoints

#### List Connected Devices
Get a list of all connected devices.

```http
GET /api/device/list
```

**Response:**
```json
{
  "devices": [
    {
      "session_id": "session-123",
      "platform": "android",
      "device_name": "Android Emulator",
      "platform_version": "11.0",
      "automation_name": "UiAutomator2",
      "status": "connected",
      "connected_at": "2024-01-01T12:00:00Z"
    }
  ],
  "count": 1
}
```

#### Connect to Device
Connect to a mobile device or emulator.

```http
POST /api/device/connect
```

**Request Body:**
```json
{
  "device_config": "android_emulator",
  "app_config": {
    "platform": "android",
    "app_package": "com.android.calculator2"
  }
}
```

**Response:**
```json
{
  "session_id": "session-456",
  "status": "connected"
}
```

### Scenario Parsing Endpoints

#### Parse Natural Language Scenario
Parse a natural language scenario into structured steps.

```http
POST /api/scenario/parse
```

**Request Body:**
```json
{
  "scenario_text": "Open calculator, add 2 plus 3, verify result",
  "app_context": {
    "platform": "android",
    "app_package": "com.android.calculator2"
  }
}
```

**Response:**
```json
{
  "name": "Parsed Scenario",
  "description": "Scenario parsed from natural language",
  "steps": [
    {
      "step_number": 1,
      "action": "launch_app",
      "target": "",
      "value": "",
      "description": "Open calculator"
    },
    {
      "step_number": 2,
      "action": "tap",
      "target": "digit_2",
      "value": "",
      "description": "add 2"
    }
  ]
}
```

## Data Models

### Test Step
```json
{
  "step_number": 1,
  "action": "tap",
  "target": "login_button",
  "value": "",
  "description": "Tap the login button",
  "expected_result": "",
  "timeout": 10
}
```

### App Configuration
```json
{
  "platform": "android",
  "app_package": "com.example.app",
  "app_activity": "com.example.MainActivity",
  "app_path": "/path/to/app.apk"
}
```

For iOS:
```json
{
  "platform": "ios",
  "bundle_id": "com.example.app",
  "app_path": "/path/to/app.ipa"
}
```

### Device Configuration
Device configurations are predefined in the `config/device_configs/` directory:
- `android_emulator.yaml`
- `ios_simulator.yaml`
- Custom device configurations

## Supported Actions

| Action | Description | Required Fields | Optional Fields |
|--------|-------------|----------------|-----------------|
| `tap` | Tap on an element | `target` | `timeout` |
| `input_text` | Enter text into a field | `target`, `value` | `clear_first`, `timeout` |
| `swipe` | Perform swipe gesture | `start_x`, `start_y`, `end_x`, `end_y` | `duration` |
| `scroll` | Scroll in a direction | `direction` | `distance` |
| `wait` | Wait for specified time | `duration` | |
| `verify_text` | Verify text content | `target`, `expected` | `timeout` |
| `verify_element` | Verify element presence | `target` | `timeout` |
| `launch_app` | Launch application | | `app_config` |
| `close_app` | Close application | | |
| `go_back` | Navigate back | | |
| `long_press` | Long press on element | `target` | `duration`, `timeout` |

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input data |
| 404 | Not Found - Resource not found |
| 500 | Internal Server Error - Framework error |

## Rate Limiting

The API currently supports up to 100 requests per minute per client. This limit may be adjusted based on system capacity.

## Examples

### Complete Test Execution Example

```bash
# 1. Check system health
curl -X GET http://localhost:5000/api/system/health

# 2. Execute a natural language test
curl -X POST http://localhost:5000/api/test/execute \
  -H "Content-Type: application/json" \
  -d '{
    "scenario_text": "Open calculator app, calculate 5 + 3, verify result is 8",
    "app_config": {
      "platform": "android",
      "app_package": "com.android.calculator2"
    },
    "device_config": "android_emulator"
  }'

# 3. Check test status
curl -X GET http://localhost:5000/api/test/status/{test_id}

# 4. List connected devices
curl -X GET http://localhost:5000/api/device/list
```

## WebSocket Support (Future)

WebSocket support for real-time test execution updates is planned for future releases.

## SDK and Client Libraries (Future)

Official SDK libraries for Python, JavaScript, and Java are planned for future releases.
