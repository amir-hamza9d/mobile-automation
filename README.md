# AI Mobile Automation Framework

A comprehensive AI-powered mobile automation testing framework that understands natural language test scenarios and executes them autonomously on mobile devices and emulators using Appium.

## 📖 Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Architecture](#architecture)
4. [Installation](#installation)
5. [Quick Start](#quick-start)
6. [Configuration](#configuration)
7. [Usage Examples](#usage-examples)
8. [Web Dashboard](#web-dashboard)
9. [REST API](#rest-api)
10. [Testing](#testing)
11. [Deployment](#deployment)
12. [Troubleshooting](#troubleshooting)
13. [Contributing](#contributing)

## 🎯 Overview

The AI Mobile Automation Framework is a next-generation mobile testing solution that combines artificial intelligence with traditional automation techniques. It allows testers and developers to write test scenarios in natural language and execute them across Android and iOS platforms with intelligent element detection and adaptive behavior.

### What Makes This Framework Special

- **Natural Language Understanding**: Write tests like "Open the app, login with valid credentials, and verify the dashboard loads"
- **AI-Powered Element Detection**: Automatically finds UI elements using multiple strategies including AI descriptions, visual recognition, and OCR
- **Adaptive Learning**: The framework learns from successful test patterns and improves over time
- **One-Click Infrastructure**: Dashboard buttons to start/stop Appium server and Android emulators
- **Real-Time Monitoring**: Live test execution with screenshots and detailed logging
- **Cross-Platform Support**: Unified API for both Android and iOS testing

## 🚀 Features

### Core Capabilities
- **Natural Language Processing**: Write test scenarios in plain English
- **AI-Powered Decision Making**: Intelligent adaptation to UI changes and unexpected scenarios
- **Multi-Platform Support**: Android and iOS automation with unified API
- **Smart Element Detection**: Multiple locator strategies with computer vision fallback
- **Visual Testing**: OCR and image recognition capabilities
- **Adaptive Learning**: Framework learns from successful patterns and improves accuracy

### Infrastructure Management
- **Dashboard Controls**: One-click Appium server and emulator management
- **Device Management**: Automatic device discovery and connection
- **Session Management**: Intelligent session handling and recovery
- **Resource Monitoring**: Real-time system health and performance metrics

### Testing & Reporting
- **Web Dashboard**: Real-time test monitoring and execution control
- **REST API**: Complete programmatic access for CI/CD integration
- **Comprehensive Reporting**: HTML, JSON, and XML reports with screenshots
- **Live Monitoring**: Real-time test execution with step-by-step progress
- **Screenshot Capture**: Automatic screenshots on steps and errors

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Dashboard │    │    REST API     │    │   CLI Interface │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────▼───────────────┐
                    │      AI Test Executor       │
                    │   (Main Controller)         │
                    └─────────────┬───────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
┌───────▼────────┐    ┌───────────▼──────────┐    ┌────────▼────────┐
│ Device Manager │    │   Action Engine      │    │ Element Finder  │
│ - Connections  │    │ - Tap, Swipe, Type   │    │ - AI Detection  │
│ - Sessions     │    │ - Gestures           │    │ - Visual Search │
│ - Health       │    │ - Validations        │    │ - OCR           │
└────────────────┘    └──────────────────────┘    └─────────────────┘
        │                         │                         │
        └─────────────────────────┼─────────────────────────┘
                                  │
                    ┌─────────────▼───────────────┐
                    │     Appium WebDriver        │
                    │   (Device Communication)    │
                    └─────────────┬───────────────┘
                                  │
                    ┌─────────────▼───────────────┐
                    │   Mobile Devices/Emulators  │
                    │   (Android & iOS)           │
                    └─────────────────────────────┘
```

### Data Flow

1. **Test Input**: Natural language or structured scenarios via Dashboard/API/CLI
2. **AI Processing**: Scenario parsing and step generation using OpenAI GPT models
3. **Device Management**: Automatic device connection and session management
4. **Element Detection**: Multi-strategy element finding (ID, AI description, visual, OCR)
5. **Action Execution**: Intelligent action execution with retry logic
6. **Result Collection**: Screenshots, logs, and metrics collection
7. **Reporting**: Real-time updates and comprehensive test reports

## 📋 Requirements

### System Requirements
- **Python**: 3.9 or higher
- **Node.js**: 14+ (for Appium)
- **Java**: 8+ (for Android automation)
- **Memory**: 8GB RAM minimum, 16GB recommended
- **Storage**: 10GB free space for logs, screenshots, and reports

### Platform-Specific Requirements

#### Android
- Android SDK (API level 21+)
- Android Studio or SDK Tools
- ADB (Android Debug Bridge)
- Android Emulator or physical device

#### iOS (macOS only)
- Xcode 12+
- iOS Simulator or physical device
- Xcode Command Line Tools
- iOS Developer account (for physical devices)

### AI Services
- OpenAI API key (for natural language processing)
- Optional: Custom AI model endpoints

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-org/ai-mobile-automation.git
cd ai-mobile-automation
```

### 2. Install Python Dependencies
```bash
# Install core dependencies
pip install -r requirements.txt

# Or install minimal dependencies for basic functionality
pip install -r requirements-minimal.txt
```

### 3. Install Appium and Drivers
```bash
# Install Appium globally
npm install -g appium

# Install Appium Doctor for diagnostics
npm install -g @appium/doctor

# Install platform drivers
appium driver install uiautomator2  # For Android
appium driver install xcuitest      # For iOS
```

### 4. Verify Installation
```bash
# Check Android setup
appium-doctor --android

# Check iOS setup (macOS only)
appium-doctor --ios
```

### 5. Configure Environment Variables
Create a `.env` file in the project root:
```bash
# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_ORG_ID=your_openai_org_id_here

# Database Configuration (optional)
DB_USERNAME=your_db_username
DB_PASSWORD=your_db_password

# Framework Configuration
FRAMEWORK_DEBUG=true
LOG_LEVEL=INFO
```

## 🚀 Quick Start

### Option 1: Using the Web Dashboard (Recommended)

The easiest way to get started is using the web dashboard with built-in infrastructure controls:

```bash
# 1. Start the framework with web dashboard
python -m src.main --server

# 2. Open your browser
open http://localhost:5000
```

**Dashboard Features:**
- ✅ **One-Click Appium Control**: Start/stop Appium server with dashboard buttons
- ✅ **Emulator Management**: Launch Android emulators directly from the dashboard
- ✅ **Device Discovery**: Automatic detection of connected devices
- ✅ **Live Test Execution**: Real-time monitoring with screenshots
- ✅ **Natural Language Input**: Write tests in plain English

### Option 2: Manual Setup

If you prefer manual control:

```bash
# 1. Start Appium Server
appium --port 4723

# 2. Start Android Emulator (if needed)
emulator -avd Pixel_7_API_34

# 3. Start the Framework
python -m src.main
```

### Option 3: Programmatic Usage

```python
from src.core.test_executor import AITestExecutor

# Initialize the executor
executor = AITestExecutor()

# Execute a natural language test
result = executor.execute_natural_language_scenario(
    "Open the calculator app, add 5 plus 3, and verify the result is 8",
    app_config={
        "platform": "android",
        "app_package": "com.android.calculator2"
    }
)

print(f"Test Status: {result['status']}")
print(f"Steps Executed: {result['steps_executed']}")
print(f"Report: {result['report_path']}")
```

### Your First Test

1. **Open the Dashboard**: Navigate to `http://localhost:5000`
2. **Start Infrastructure**: Click "Start" buttons for Appium and Emulator
3. **Write Your Test**: In the Natural Language tab, enter:
   ```
   Open the calculator app
   Clear any existing calculations
   Tap 5, then plus, then 3, then equals
   Verify the result shows 8
   ```
4. **Configure App**: Set app package to `com.android.calculator2`
5. **Execute**: Click "Execute Test" and watch it run in real-time!

## 🔧 Configuration

The framework uses a hierarchical configuration system with YAML files in the `config/` directory:

### Main Configuration (`config/default_config.yaml`)

```yaml
# Framework Settings
framework:
  name: "AI Mobile Automation"
  version: "1.0.0"
  debug: true
  max_retry_attempts: 3
  default_timeout: 30

# Appium Configuration
appium:
  host: "localhost"
  port: 4723
  command_timeout: 60
  new_command_timeout: 300

# AI Configuration
ai:
  provider: "openai"
  model: "gpt-4"
  max_tokens: 2000
  temperature: 0.1
  openai:
    api_key: "${OPENAI_API_KEY}"
    org_id: "${OPENAI_ORG_ID}"

# Web API Configuration
api:
  host: "0.0.0.0"
  port: 5000
  debug: true
  cors_enabled: true

# Test Execution Configuration
test_execution:
  screenshot_on_step: true
  screenshot_on_error: true
  video_recording: false
  parallel_execution: false
  max_parallel_tests: 3

# Reporting Configuration
reporting:
  formats: ["html", "json", "xml"]
  output_directory: "./reports"
  include_screenshots: true
  include_logs: true
  retention_days: 30
```

### Device Configurations (`config/device_configs/`)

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
  newCommandTimeout: 300
  autoGrantPermissions: true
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
  newCommandTimeout: 300
```

### App Profiles (`config/app_profiles/`)

App profiles define element mappings and app-specific configurations:

```yaml
# calculator.yaml
app_info:
  name: "Calculator"
  type: "native"
  platforms:
    android:
      package: "com.android.calculator2"
      activity: "com.android.calculator2.Calculator"
    ios:
      bundle_id: "com.apple.calculator"

elements:
  android:
    numbers:
      "0": "com.android.calculator2:id/digit_0"
      "1": "com.android.calculator2:id/digit_1"
      "2": "com.android.calculator2:id/digit_2"
      "3": "com.android.calculator2:id/digit_3"
      "4": "com.android.calculator2:id/digit_4"
      "5": "com.android.calculator2:id/digit_5"
    operators:
      "plus": "com.android.calculator2:id/op_add"
      "minus": "com.android.calculator2:id/op_sub"
      "equals": "com.android.calculator2:id/eq"
    display:
      "result": "com.android.calculator2:id/result"
  ios:
    numbers:
      "0": "//XCUIElementTypeButton[@name='0']"
      "1": "//XCUIElementTypeButton[@name='1']"
    operators:
      "plus": "//XCUIElementTypeButton[@name='+']"
      "equals": "//XCUIElementTypeButton[@name='=']"
```

## 📖 Usage Examples

### Natural Language Scenarios

The framework excels at understanding natural language test descriptions:

```python
from src.core.test_executor import AITestExecutor

executor = AITestExecutor()

# Simple calculator test
result = executor.execute_natural_language_scenario(
    """
    Open the calculator app
    Clear any existing calculations
    Tap the number 5
    Tap the plus button
    Tap the number 3
    Tap the equals button
    Verify the result shows 8
    """,
    app_config={
        "platform": "android",
        "app_package": "com.android.calculator2"
    }
)

# E-commerce scenario
result = executor.execute_natural_language_scenario(
    """
    Open the shopping app
    Search for 'iPhone 13'
    Select the first product from results
    Add the item to cart
    Navigate to cart
    Verify the iPhone 13 is in the cart
    Proceed to checkout
    """,
    app_config={
        "platform": "android",
        "app_package": "com.example.shop"
    }
)

# Login flow
result = executor.execute_natural_language_scenario(
    """
    Launch the app
    Tap on the login button
    Enter email 'test@example.com' in the email field
    Enter password 'password123' in the password field
    Tap the sign in button
    Wait for the dashboard to load
    Verify welcome message appears
    """,
    app_config={
        "platform": "android",
        "app_package": "com.example.app"
    }
)
```

### Structured JSON Scenarios

For more precise control, use structured JSON format:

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
  ]
}
```

### Supported Actions

| Action | Description | Parameters | Example |
|--------|-------------|------------|---------|
| `tap` | Tap on an element | `target` | "Tap the login button" |
| `input_text` | Enter text in a field | `target`, `value` | "Enter username 'testuser'" |
| `swipe` | Swipe gesture | `start_x`, `start_y`, `end_x`, `end_y` | "Swipe left on the screen" |
| `scroll` | Scroll in direction | `direction`, `distance` | "Scroll down to see more" |
| `wait` | Wait for specified time | `duration` | "Wait 3 seconds" |
| `verify_text` | Verify text content | `target`, `expected` | "Verify result shows 'Success'" |
| `verify_element` | Verify element exists | `target` | "Verify login button is visible" |
| `launch_app` | Launch application | - | "Open the calculator app" |
| `go_back` | Navigate back | - | "Go back to previous screen" |
| `take_screenshot` | Capture screenshot | - | "Take a screenshot" |

### Using the API Programmatically

```python
import requests

# Execute test via REST API
response = requests.post('http://localhost:5000/api/test/execute', json={
    'scenario_text': 'Open calculator, add 2 plus 3, verify result is 5',
    'app_config': {
        'platform': 'android',
        'app_package': 'com.android.calculator2'
    },
    'device_config': 'android_emulator'
})

result = response.json()
test_id = result['test_id']

# Monitor test progress
status_response = requests.get(f'http://localhost:5000/api/test/status/{test_id}')
status = status_response.json()

print(f"Test Status: {status['status']}")
print(f"Steps Completed: {status['steps_executed']}")
```

## 📊 Web Dashboard

The web dashboard is the primary interface for managing and monitoring tests. Access it at `http://localhost:5000`.

### Dashboard Features

#### 🎛️ Infrastructure Control Panel
- **Appium Server Management**:
  - ✅ Start/Stop Appium server with one click
  - ✅ Real-time status monitoring
  - ✅ Port configuration and health checks

- **Android Emulator Control**:
  - ✅ Launch/Stop emulators from dropdown
  - ✅ Emulator selection (Pixel_7_API_34, etc.)
  - ✅ Connection status monitoring

- **Device Management**:
  - ✅ Automatic device discovery
  - ✅ Connection status for all devices
  - ✅ Platform detection (Android/iOS)

#### 🧪 Test Execution Panel
- **Natural Language Tab**: Write tests in plain English
- **Structured Tab**: Use JSON format for precise control
- **App Configuration**: Set app package, bundle ID, activity
- **Device Selection**: Choose target device/emulator
- **Real-time Execution**: Live progress with step-by-step updates

#### 📈 System Status Panel
- **Active Tests**: Number of currently running tests
- **Connected Devices**: List of available devices with status
- **Framework Health**: Overall system status and performance
- **Resource Usage**: Memory and CPU monitoring

#### 📋 Test Results Panel
- **Test History**: Chronological list of all test executions
- **Detailed Reports**: Comprehensive test reports with metrics
- **Screenshots Gallery**: All captured screenshots organized by test
- **Execution Logs**: Step-by-step logs with timestamps
- **Export Options**: Download reports in HTML, JSON, or XML

### Dashboard Usage

1. **Start Infrastructure**:
   ```
   Dashboard → System Status → Click "Start" for Appium
   Dashboard → System Status → Select emulator → Click "Start"
   ```

2. **Execute Natural Language Test**:
   ```
   Dashboard → Test Execution → Natural Language Tab
   Enter: "Open calculator, add 5 plus 3, verify result is 8"
   Set App Package: "com.android.calculator2"
   Click "Execute Test"
   ```

3. **Monitor Execution**:
   ```
   Dashboard → Test Results → View live progress
   Dashboard → Screenshots → See real-time captures
   Dashboard → Logs → Monitor detailed execution steps
   ```

4. **View Reports**:
   ```
   Dashboard → Test Results → Click test ID
   Download comprehensive HTML report
   View screenshot gallery
   Export data in multiple formats
   ```

## 🌐 REST API

The framework provides a comprehensive REST API for programmatic access and CI/CD integration.

### Base URL
```
http://localhost:5000/api
```

### Authentication
Currently no authentication required. API keys may be added in future versions.

### Core Endpoints

#### System Endpoints

**Health Check**
```http
GET /api/system/health
```
Response:
```json
{
  "status": "healthy",
  "framework_status": {
    "framework_version": "1.0.0",
    "status": "running",
    "active_sessions": 1,
    "active_tests": 0
  }
}
```

**System Information**
```http
GET /api/system/info
```

#### Test Execution Endpoints

**Execute Natural Language Test**
```http
POST /api/test/execute
Content-Type: application/json

{
  "scenario_text": "Open calculator, add 5 plus 3, verify result is 8",
  "app_config": {
    "platform": "android",
    "app_package": "com.android.calculator2"
  },
  "device_config": "android_emulator"
}
```

**Execute Structured Test**
```http
POST /api/test/execute-structured
Content-Type: application/json

{
  "name": "Calculator Test",
  "steps": [
    {"action": "launch_app", "description": "Launch calculator"},
    {"action": "tap", "target": "digit_5", "description": "Tap 5"},
    {"action": "tap", "target": "op_add", "description": "Tap plus"},
    {"action": "verify_text", "target": "result", "expected": "8"}
  ],
  "app_config": {"platform": "android", "app_package": "com.android.calculator2"}
}
```

**Get Test Status**
```http
GET /api/test/status/{test_id}
```

**Get Test Report**
```http
GET /api/test/report/{test_id}
```

#### Device Management Endpoints

**List Devices**
```http
GET /api/device/list
```

**Connect Device**
```http
POST /api/device/connect
Content-Type: application/json

{
  "device_config": "android_emulator",
  "app_config": {"app_package": "com.android.calculator2"}
}
```

**Disconnect Device**
```http
POST /api/device/disconnect/{session_id}
```

#### Infrastructure Control Endpoints

**Appium Server Control**
```http
POST /api/appium/start    # Start Appium server
POST /api/appium/stop     # Stop Appium server
GET  /api/appium/status   # Check Appium status
```

**Emulator Control**
```http
POST /api/emulator/start  # Start Android emulator
POST /api/emulator/stop   # Stop Android emulator
GET  /api/emulator/status # Check emulator status
GET  /api/emulator/list   # List available emulators
```

### Response Format

All API responses follow a consistent format:

**Success Response:**
```json
{
  "success": true,
  "data": {},
  "message": "Operation completed successfully",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "ValidationError",
  "message": "Invalid app_package format",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### API Usage Examples

#### Python
```python
import requests

# Start infrastructure
requests.post('http://localhost:5000/api/appium/start')
requests.post('http://localhost:5000/api/emulator/start',
              json={'emulator_name': 'Pixel_7_API_34'})

# Execute test
response = requests.post('http://localhost:5000/api/test/execute', json={
    'scenario_text': 'Open settings, navigate to about phone',
    'app_config': {'platform': 'android', 'app_package': 'com.android.settings'}
})

test_id = response.json()['test_id']

# Monitor progress
status = requests.get(f'http://localhost:5000/api/test/status/{test_id}')
print(f"Status: {status.json()['status']}")
```

#### cURL
```bash
# Execute test
curl -X POST http://localhost:5000/api/test/execute \
  -H "Content-Type: application/json" \
  -d '{
    "scenario_text": "Open calculator and add 2 plus 3",
    "app_config": {"platform": "android", "app_package": "com.android.calculator2"}
  }'

# Check test status
curl http://localhost:5000/api/test/status/550e8400-e29b-41d4-a716-446655440000
```

#### JavaScript/Node.js
```javascript
const axios = require('axios');

async function runTest() {
  // Execute test
  const response = await axios.post('http://localhost:5000/api/test/execute', {
    scenario_text: 'Open calculator, multiply 4 by 5, verify result is 20',
    app_config: {
      platform: 'android',
      app_package: 'com.android.calculator2'
    }
  });

  const testId = response.data.test_id;
  console.log(`Test started: ${testId}`);

  // Poll for completion
  let status = 'running';
  while (status === 'running') {
    await new Promise(resolve => setTimeout(resolve, 2000));
    const statusResponse = await axios.get(`http://localhost:5000/api/test/status/${testId}`);
    status = statusResponse.data.status;
    console.log(`Status: ${status}`);
  }
}

runTest();
```

## 🧪 Testing

The framework includes comprehensive testing capabilities for both the framework itself and your mobile applications.

### Running Framework Tests

```bash
# Install test dependencies
pip install -r requirements.txt

# Run unit tests
pytest tests/unit/ -v

# Run integration tests (requires Appium server)
pytest tests/integration/ -v

# Run all tests with coverage
pytest --cov=src tests/ --cov-report=html

# Run specific test categories
pytest tests/unit/test_element_finder.py -v
pytest tests/integration/test_calculator.py -v
```

### Sample Test Scenarios

The framework includes sample scenarios in `tests/sample_scenarios/`:

```bash
# Run calculator tests
python -m src.main --test tests/sample_scenarios/calculator_tests.yaml

# Run login flow tests
python -m src.main --test tests/sample_scenarios/login_tests.yaml

# Run e-commerce tests
python -m src.main --test tests/sample_scenarios/ecommerce_tests.yaml
```

### Writing Your Own Tests

Create test scenario files in YAML format:

```yaml
# my_test.yaml
name: "My Custom Test"
description: "Test my mobile app functionality"
app_config:
  platform: "android"
  app_package: "com.mycompany.myapp"

scenarios:
  - name: "Login Test"
    description: "Test user login functionality"
    steps:
      - action: "launch_app"
        description: "Launch the app"
      - action: "tap"
        target: "login_button"
        description: "Tap login button"
      - action: "input_text"
        target: "email_field"
        value: "test@example.com"
        description: "Enter email"
      - action: "verify_text"
        target: "welcome_message"
        expected: "Welcome back!"
        description: "Verify welcome message"
```

### Test Reporting

Tests generate comprehensive reports in multiple formats:

- **HTML Reports**: `reports/{test_id}_report.html`
- **JSON Reports**: `reports/{test_id}_report.json`
- **Screenshots**: `screenshots/{test_id}/`
- **Logs**: `logs/tests/{test_id}.log`

## 🐳 Docker Support

### Using Docker Compose (Recommended)

The easiest way to run the entire stack:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f ai-mobile-automation

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

**Services included:**
- AI Mobile Automation Framework
- Appium Server
- Android Emulator (if configured)
- Database (SQLite/PostgreSQL)

### Using Docker Only

```bash
# Build the image
docker build -t ai-mobile-automation .

# Run the container
docker run -d \
  --name ai-mobile-automation \
  -p 5000:5000 \
  -p 4723:4723 \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/reports:/app/reports \
  -v $(pwd)/screenshots:/app/screenshots \
  -e OPENAI_API_KEY=your_api_key \
  ai-mobile-automation

# View logs
docker logs -f ai-mobile-automation

# Stop container
docker stop ai-mobile-automation
```

### Docker Environment Variables

```bash
# Required
OPENAI_API_KEY=your_openai_api_key

# Optional
OPENAI_ORG_ID=your_org_id
FRAMEWORK_DEBUG=true
LOG_LEVEL=INFO
API_PORT=5000
APPIUM_PORT=4723
```

## 🚀 Deployment

### Local Development

```bash
# Development mode with auto-reload
python -m src.main --server --verbose

# Production mode
python -m src.main --server --config config/production_config.yaml
```

### Cloud Deployment

#### AWS ECS
```bash
# Use the deployment script
./scripts/deploy.sh aws -e production -v 1.0.0

# Or manually with AWS CLI
aws ecs create-service \
  --cluster ai-mobile-automation \
  --service-name ai-mobile-automation \
  --task-definition ai-mobile-automation:1 \
  --desired-count 1
```

#### Google Cloud Run
```bash
# Deploy to Cloud Run
./scripts/deploy.sh gcp -e production

# Or manually
gcloud run deploy ai-mobile-automation \
  --image gcr.io/your-project/ai-mobile-automation \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### Azure Container Instances
```bash
# Deploy to Azure
./scripts/deploy.sh azure -e production

# Or manually
az container create \
  --resource-group ai-mobile-automation \
  --name ai-mobile-automation \
  --image your-registry/ai-mobile-automation:latest \
  --ports 5000 4723
```

#### Kubernetes
```bash
# Deploy to Kubernetes
./scripts/deploy.sh k8s -e production

# Or manually
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

### Environment-Specific Configurations

Create environment-specific config files:

```bash
config/
├── default_config.yaml      # Base configuration
├── development_config.yaml  # Development overrides
├── staging_config.yaml      # Staging environment
└── production_config.yaml   # Production environment
```

### Monitoring and Observability

#### Built-in Monitoring
- **Health Checks**: `/api/system/health`
- **Metrics**: `/api/system/metrics`
- **Status Dashboard**: Real-time system status

#### External Monitoring (Optional)
```bash
# Start monitoring stack
docker-compose -f docker-compose.monitoring.yml up -d

# Access dashboards
# Grafana: http://localhost:3000 (admin/admin)
# Prometheus: http://localhost:9090
```

### Scaling Considerations

#### Horizontal Scaling
- Run multiple framework instances
- Use load balancer for API requests
- Shared database for test results
- Distributed device management

#### Vertical Scaling
- Increase memory for AI processing
- More CPU cores for parallel test execution
- SSD storage for faster screenshot/video processing

## 🔧 Troubleshooting

### Common Issues and Solutions

#### Appium Connection Failed
```
Error: Could not connect to Appium server at http://localhost:4723
```

**Solutions:**
1. **Use Dashboard Controls**: Click "Start" button in the Appium Server section
2. **Manual Start**: `appium --port 4723 --allow-cors`
3. **Check Port**: Ensure port 4723 is not in use: `lsof -i :4723`
4. **Verify Installation**: `appium --version`

#### Element Not Found
```
Error: Element not found: login_button
```

**Solutions:**
1. **Use AI Descriptions**: Instead of IDs, use natural language like "the blue login button"
2. **Check App Profile**: Verify element mappings in `config/app_profiles/`
3. **Enable Visual Detection**: Set `use_visual_detection: true` in config
4. **Increase Timeout**: Adjust `default_timeout` in configuration
5. **Take Screenshot**: Use dashboard to see current screen state

#### Device Connection Issues
```
Error: No devices connected or device not responding
```

**Solutions:**
1. **Use Dashboard**: Click "Start" button in the Emulator section
2. **Check ADB**: `adb devices` should show your device
3. **Restart ADB**: `adb kill-server && adb start-server`
4. **Verify Emulator**: Ensure emulator is fully booted
5. **Check USB Debugging**: Enable on physical devices

#### AI Services Not Working
```
Warning: AI services not configured or not responding
```

**Solutions:**
1. **Set API Key**: Add `OPENAI_API_KEY=your_key` to `.env` file
2. **Check Quota**: Verify OpenAI API usage limits
3. **Test Connection**: Use dashboard to test AI parsing
4. **Fallback Mode**: Framework works without AI for structured tests

#### Memory Issues
```
Error: Out of memory during test execution
```

**Solutions:**
1. **Increase Memory**: Allocate more RAM to Python process
2. **Reduce Screenshots**: Set `screenshot_on_step: false`
3. **Clean Old Data**: Remove old reports and screenshots
4. **Limit Parallel Tests**: Reduce `max_parallel_tests` in config

#### Performance Issues
```
Tests running slowly or timing out
```

**Solutions:**
1. **Optimize Timeouts**: Adjust wait times in configuration
2. **Use Faster Emulator**: Switch to x86_64 emulator images
3. **Reduce Logging**: Set log level to WARNING or ERROR
4. **Close Unused Apps**: Free up system resources

### Debug Mode

Enable detailed logging for troubleshooting:

```yaml
# config/default_config.yaml
framework:
  debug: true

logging:
  level: "DEBUG"
  console_output: true
  file_output: true
```

Or use command line:
```bash
python -m src.main --verbose
```

### Log Files

Check these log files for detailed error information:

- **Framework Logs**: `logs/automation.log`
- **Test Logs**: `logs/tests/{test_id}.log`
- **API Logs**: `logs/api.log`
- **Device Logs**: `logs/devices/{session_id}.log`

### Getting Help

1. **Check Documentation**: Review `docs/` directory
2. **Search Issues**: Look for similar problems in GitHub issues
3. **Enable Debug Mode**: Get detailed logs before reporting
4. **Provide Context**: Include logs, configuration, and steps to reproduce

## 📝 Contributing

We welcome contributions! Here's how to get started:

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/your-username/ai-mobile-automation.git
cd ai-mobile-automation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run tests to verify setup
pytest tests/unit/ -v
```

### Development Workflow

1. **Create Feature Branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**:
   - Follow PEP 8 style guidelines
   - Add type hints where appropriate
   - Write comprehensive docstrings
   - Add unit tests for new functionality

3. **Test Your Changes**:
   ```bash
   # Run unit tests
   pytest tests/unit/ -v

   # Run integration tests
   pytest tests/integration/ -v

   # Check code style
   flake8 src/

   # Check type hints
   mypy src/
   ```

4. **Submit Pull Request**:
   - Provide clear description of changes
   - Include test results
   - Reference any related issues

### Code Style Guidelines

- **Python**: Follow PEP 8
- **Docstrings**: Use Google style
- **Type Hints**: Required for public APIs
- **Testing**: Aim for >90% code coverage
- **Commits**: Use conventional commit messages

### Areas for Contribution

- 🤖 **AI Integration**: Improve natural language processing
- 📱 **Platform Support**: Add new mobile platforms
- 🔧 **Element Detection**: Enhance element finding strategies
- 📊 **Reporting**: Improve test reports and analytics
- 🌐 **API**: Extend REST API functionality
- 📚 **Documentation**: Improve guides and examples

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- **User Guide**: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- **API Reference**: [docs/API_REFERENCE.md](docs/API_REFERENCE.md)
- **Configuration Guide**: [docs/CONFIGURATION.md](docs/CONFIGURATION.md)

### Community
- **GitHub Issues**: [Report bugs and request features](https://github.com/your-org/ai-mobile-automation/issues)
- **GitHub Discussions**: [Ask questions and share ideas](https://github.com/your-org/ai-mobile-automation/discussions)
- **Stack Overflow**: Tag questions with `ai-mobile-automation`

### Commercial Support
For enterprise support, training, and custom development:
- Email: support@your-company.com
- Website: https://your-company.com/ai-mobile-automation

## 🗺️ Roadmap

### Version 1.1 (Q2 2024)
- [ ] **Enhanced AI Models**: GPT-4 Turbo integration
- [ ] **iOS Support**: Complete iOS automation capabilities
- [ ] **Visual Testing**: Advanced image comparison
- [ ] **Performance Testing**: Load and stress testing features

### Version 1.2 (Q3 2024)
- [ ] **Cloud Integration**: AWS Device Farm, Firebase Test Lab
- [ ] **Test Recording**: Record and replay test scenarios
- [ ] **Multi-language Support**: Spanish, French, German localization
- [ ] **Advanced Analytics**: ML-powered test insights

### Version 2.0 (Q4 2024)
- [ ] **Cross-platform Testing**: Web, desktop, and mobile unified
- [ ] **AI Test Generation**: Automatic test creation from app analysis
- [ ] **Collaborative Testing**: Team features and shared test libraries
- [ ] **Enterprise Features**: SSO, RBAC, audit logging

### Long-term Vision
- **Self-Healing Tests**: Automatically adapt to UI changes
- **Intelligent Test Optimization**: AI-driven test suite optimization
- **Natural Language Reporting**: AI-generated test summaries
- **Predictive Testing**: Identify potential issues before they occur

---

## 🚀 Quick Links

- **🏠 Dashboard**: http://localhost:5000
- **📖 API Docs**: http://localhost:5000/docs/
- **🔧 Configuration**: [config/default_config.yaml](config/default_config.yaml)
- **📊 Sample Tests**: [tests/sample_scenarios/](tests/sample_scenarios/)
- **🐛 Report Issues**: [GitHub Issues](https://github.com/your-org/ai-mobile-automation/issues)

---

**Made with ❤️ by the AI Mobile Automation Team**

*Empowering teams to build better mobile applications through intelligent automation.*
