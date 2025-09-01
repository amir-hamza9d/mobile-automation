# AI Mobile Automation Framework - User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Configuration](#configuration)
5. [Writing Test Scenarios](#writing-test-scenarios)
6. [Using the Dashboard](#using-the-dashboard)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)
9. [Best Practices](#best-practices)

## Introduction

The AI Mobile Automation Framework is a comprehensive solution for automating mobile application testing using artificial intelligence and natural language processing. It allows you to write test scenarios in plain English and execute them on Android and iOS devices.

### Key Features

- **Natural Language Testing**: Write tests in plain English
- **AI-Powered Element Detection**: Intelligent element finding with multiple strategies
- **Cross-Platform Support**: Android and iOS automation
- **Visual Testing**: OCR and image recognition capabilities
- **Web Dashboard**: Real-time monitoring and reporting
- **REST API**: Programmatic test execution
- **Adaptive Learning**: Framework learns from successful patterns

## Installation

### Prerequisites

- Python 3.9 or higher
- Node.js 14+ (for Appium)
- Java 8+ (for Android automation)
- Android SDK
- Xcode (for iOS automation on macOS)

### Step 1: Install Python Dependencies

```bash
git clone https://github.com/your-org/ai-mobile-automation.git
cd ai-mobile-automation
pip install -r requirements.txt
```

### Step 2: Install Appium

```bash
npm install -g appium
npm install -g @appium/doctor
appium driver install uiautomator2
appium driver install xcuitest  # For iOS
```

### Step 3: Verify Installation

```bash
appium-doctor --android
appium-doctor --ios  # For iOS
```

### Step 4: Configure Environment

Create a `.env` file in the project root:

```bash
cp .env.example .env
# Edit .env with your configuration
```

## Quick Start

### 1. Start Appium Server

```bash
appium --port 4723
```

### 2. Start the Framework

```bash
python -m src.main
```

### 3. Run Your First Test

#### Using Natural Language

```python
from src.core.test_executor import AITestExecutor

executor = AITestExecutor()
result = executor.execute_natural_language_scenario(
    "Open the calculator app, add 5 plus 3, and verify the result is 8",
    app_config={
        "platform": "android",
        "app_package": "com.android.calculator2"
    }
)

print(f"Test result: {result['status']}")
```

#### Using the Web Dashboard

1. Open your browser and go to `http://localhost:5000`
2. Enter your test scenario in natural language
3. Configure the app settings
4. Click "Execute Test"
5. Monitor the test execution in real-time

## Configuration

### Main Configuration File

The main configuration is located in `config/default_config.yaml`. Key sections include:

#### Framework Settings
```yaml
framework:
  name: "AI Mobile Automation"
  version: "1.0.0"
  debug: true
  max_retry_attempts: 3
  default_timeout: 30
```

#### Appium Configuration
```yaml
appium:
  host: "localhost"
  port: 4723
  command_timeout: 60
  new_command_timeout: 300
```

#### AI Configuration
```yaml
ai:
  provider: "openai"
  model: "gpt-4"
  max_tokens: 2000
  temperature: 0.1
  openai:
    api_key: "${OPENAI_API_KEY}"
```

### Device Configurations

Device configurations are stored in `config/device_configs/`:

#### Android Emulator (`android_emulator.yaml`)
```yaml
device_info:
  name: "Android Emulator"
  type: "emulator"
  platform: "android"

capabilities:
  platformName: "Android"
  platformVersion: "11.0"
  deviceName: "Android Emulator"
  automationName: "UiAutomator2"
```

#### iOS Simulator (`ios_simulator.yaml`)
```yaml
device_info:
  name: "iPhone Simulator"
  type: "simulator"
  platform: "ios"

capabilities:
  platformName: "iOS"
  platformVersion: "15.0"
  deviceName: "iPhone 13"
  automationName: "XCUITest"
```

### App Profiles

App profiles define element mappings for specific applications in `config/app_profiles/`:

```yaml
# calculator.yaml
app_info:
  name: "Calculator"
  type: "native"
  platforms:
    android:
      package: "com.android.calculator2"
      activity: "com.android.calculator2.Calculator"

elements:
  android:
    numbers:
      "0": "com.android.calculator2:id/digit_0"
      "1": "com.android.calculator2:id/digit_1"
    operators:
      "plus": "com.android.calculator2:id/op_add"
      "equals": "com.android.calculator2:id/eq"
```

## Writing Test Scenarios

### Natural Language Scenarios

Write test scenarios in plain English:

```text
1. Open the calculator app
2. Clear any existing calculations
3. Tap the number 5
4. Tap the plus button
5. Tap the number 3
6. Tap the equals button
7. Verify the result shows 8
```

### Structured Scenarios

For more control, use structured JSON format:

```json
{
  "name": "Calculator Addition Test",
  "description": "Test basic addition functionality",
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
      "action": "verify_text",
      "target": "result",
      "expected": "8",
      "description": "Verify result is 8"
    }
  ]
}
```

### Supported Actions

| Action | Description | Example |
|--------|-------------|---------|
| `tap` | Tap on an element | "Tap the login button" |
| `input_text` | Enter text | "Enter username 'testuser'" |
| `swipe` | Swipe gesture | "Swipe left on the screen" |
| `scroll` | Scroll in direction | "Scroll down to see more options" |
| `wait` | Wait for time | "Wait 3 seconds" |
| `verify_text` | Verify text content | "Verify the result shows 'Success'" |
| `launch_app` | Launch application | "Open the calculator app" |
| `go_back` | Navigate back | "Go back to previous screen" |

## Using the Dashboard

### Accessing the Dashboard

1. Start the framework: `python -m src.main --server`
2. Open browser: `http://localhost:5000`

### Dashboard Features

#### Test Execution Panel
- **Natural Language Tab**: Write tests in plain English
- **Structured Tab**: Use JSON format for precise control
- **App Configuration**: Set app package, bundle ID, etc.
- **Device Selection**: Choose target device/emulator

#### System Status Panel
- **Active Tests**: Number of currently running tests
- **Connected Devices**: List of available devices
- **Framework Health**: Overall system status

#### Test Results Panel
- **Test History**: View past test executions
- **Detailed Reports**: Access comprehensive test reports
- **Screenshots**: View captured screenshots
- **Execution Logs**: Detailed step-by-step logs

### Real-time Monitoring

The dashboard provides real-time updates during test execution:
- Live status updates
- Step-by-step progress
- Screenshot capture
- Error notifications

## Advanced Features

### AI-Powered Element Detection

The framework uses multiple strategies to find elements:

1. **Traditional Locators**: ID, XPath, class name
2. **AI Description Matching**: Natural language element descriptions
3. **Visual Similarity**: Template matching and image recognition
4. **OCR Text Detection**: Find elements by visible text

### Adaptive Learning

The framework learns from successful test executions:
- **Element Mapping**: Remembers successful locators
- **Pattern Recognition**: Identifies common interaction patterns
- **Failure Recovery**: Learns from failed attempts

### Computer Vision

Advanced visual testing capabilities:
- **OCR Text Extraction**: Read text from screenshots
- **Template Matching**: Find UI elements by appearance
- **Image Comparison**: Detect visual changes
- **Layout Analysis**: Understand screen structure

### API Integration

Use the REST API for programmatic access:

```python
import requests

# Execute test via API
response = requests.post('http://localhost:5000/api/test/execute', json={
    'scenario_text': 'Open app and login with user credentials',
    'app_config': {
        'platform': 'android',
        'app_package': 'com.example.app'
    }
})

result = response.json()
print(f"Test ID: {result['test_id']}")
```

## Troubleshooting

### Common Issues

#### Appium Connection Failed
```
Error: Could not connect to Appium server
```
**Solution**: Ensure Appium server is running on the correct port:
```bash
appium --port 4723
```

#### Element Not Found
```
Error: Element not found: login_button
```
**Solutions**:
1. Check element locator in app profile
2. Use AI description: "the blue login button"
3. Enable visual element detection
4. Increase wait timeout

#### Device Connection Issues
```
Error: No devices connected
```
**Solutions**:
1. Check device/emulator is running
2. Verify ADB connection: `adb devices`
3. Check device configuration file
4. Restart Appium server

#### AI Services Not Working
```
Warning: AI services not configured
```
**Solution**: Configure OpenAI API key in `.env` file:
```bash
OPENAI_API_KEY=your_api_key_here
```

### Debug Mode

Enable debug mode for detailed logging:

```yaml
# config/default_config.yaml
framework:
  debug: true

logging:
  level: "DEBUG"
```

### Log Files

Check log files for detailed error information:
- Framework logs: `logs/automation.log`
- Test logs: `logs/tests/{test_id}.log`

## Best Practices

### Writing Effective Test Scenarios

1. **Be Specific**: Use clear, unambiguous descriptions
   - Good: "Tap the blue 'Login' button at the bottom"
   - Bad: "Click something"

2. **Use App-Specific Terms**: Reference elements by their visible text or labels
   - Good: "Enter email in the 'Email Address' field"
   - Bad: "Type in the first input box"

3. **Include Verification Steps**: Always verify expected outcomes
   - Good: "Verify the welcome message appears"
   - Bad: "Login should work"

### Element Identification

1. **Prefer Stable Locators**: Use IDs and accessibility labels when available
2. **Create App Profiles**: Define element mappings for reusability
3. **Use AI Descriptions**: Leverage natural language for dynamic UIs
4. **Fallback Strategies**: Configure multiple locator strategies

### Test Organization

1. **Modular Tests**: Break complex scenarios into smaller, focused tests
2. **Reusable Components**: Create common action sequences
3. **Data-Driven Testing**: Parameterize tests with different data sets
4. **Environment Separation**: Use different configurations for dev/test/prod

### Performance Optimization

1. **Minimize Screenshots**: Only capture when necessary
2. **Optimize Timeouts**: Use appropriate wait times
3. **Parallel Execution**: Run tests concurrently when possible
4. **Resource Cleanup**: Properly disconnect devices and close apps

### Maintenance

1. **Regular Updates**: Keep Appium and drivers updated
2. **Monitor Logs**: Review logs for warnings and errors
3. **Clean Old Data**: Regularly clean up old reports and screenshots
4. **Backup Configurations**: Version control your configurations

## Getting Help

- **Documentation**: Check the `docs/` directory for detailed guides
- **API Reference**: See `docs/API_REFERENCE.md` for API documentation
- **GitHub Issues**: Report bugs and request features
- **Community**: Join discussions and get help from other users

## Next Steps

1. **Explore Examples**: Check `tests/sample_scenarios/` for example tests
2. **Customize Configuration**: Adapt settings for your environment
3. **Create App Profiles**: Define element mappings for your applications
4. **Integrate with CI/CD**: Set up automated test execution
5. **Scale Testing**: Configure parallel execution and cloud devices
