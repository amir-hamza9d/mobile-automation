#!/bin/bash

# AI Mobile Automation Framework - Dependency Installation Script
# This script installs all required dependencies for the framework

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        if command -v apt-get &> /dev/null; then
            DISTRO="ubuntu"
        elif command -v yum &> /dev/null; then
            DISTRO="centos"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        OS="windows"
    else
        OS="unknown"
    fi
    
    log_info "Detected OS: $OS"
}

# Check if command exists
command_exists() {
    command -v "$1" &> /dev/null
}

# Install Python dependencies
install_python_deps() {
    log_info "Installing Python dependencies..."
    
    # Check Python version
    if command_exists python3; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
        log_info "Python version: $PYTHON_VERSION"
        
        if [[ $(echo "$PYTHON_VERSION >= 3.9" | bc -l) -eq 1 ]]; then
            log_success "Python version is compatible"
        else
            log_error "Python 3.9+ is required. Current version: $PYTHON_VERSION"
            exit 1
        fi
    else
        log_error "Python 3 is not installed"
        exit 1
    fi
    
    # Upgrade pip
    log_info "Upgrading pip..."
    python3 -m pip install --upgrade pip
    
    # Install requirements
    log_info "Installing Python packages from requirements.txt..."
    python3 -m pip install -r requirements.txt
    
    log_success "Python dependencies installed successfully"
}

# Install Node.js and npm dependencies
install_node_deps() {
    log_info "Installing Node.js dependencies..."
    
    # Check if Node.js is installed
    if command_exists node; then
        NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
        log_info "Node.js version: v$NODE_VERSION"
        
        if [[ $NODE_VERSION -ge 14 ]]; then
            log_success "Node.js version is compatible"
        else
            log_error "Node.js 14+ is required. Current version: v$NODE_VERSION"
            exit 1
        fi
    else
        log_error "Node.js is not installed"
        install_nodejs
    fi
    
    # Install Appium globally
    log_info "Installing Appium..."
    npm install -g appium@latest
    
    # Install Appium Doctor
    log_info "Installing Appium Doctor..."
    npm install -g @appium/doctor
    
    # Install Appium drivers
    log_info "Installing Appium drivers..."
    appium driver install uiautomator2
    appium driver install xcuitest
    
    log_success "Node.js dependencies installed successfully"
}

# Install Node.js based on OS
install_nodejs() {
    log_info "Installing Node.js..."
    
    case $OS in
        "macos")
            if command_exists brew; then
                brew install node
            else
                log_error "Homebrew not found. Please install Node.js manually from https://nodejs.org"
                exit 1
            fi
            ;;
        "linux")
            case $DISTRO in
                "ubuntu")
                    curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
                    sudo apt-get install -y nodejs
                    ;;
                "centos")
                    curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
                    sudo yum install -y nodejs npm
                    ;;
                *)
                    log_error "Unsupported Linux distribution. Please install Node.js manually"
                    exit 1
                    ;;
            esac
            ;;
        "windows")
            log_error "Please install Node.js manually from https://nodejs.org"
            exit 1
            ;;
        *)
            log_error "Unsupported OS. Please install Node.js manually"
            exit 1
            ;;
    esac
}

# Install system dependencies
install_system_deps() {
    log_info "Installing system dependencies..."
    
    case $OS in
        "macos")
            install_macos_deps
            ;;
        "linux")
            install_linux_deps
            ;;
        "windows")
            log_warning "Windows system dependencies must be installed manually"
            ;;
        *)
            log_warning "Unknown OS. Some dependencies may need manual installation"
            ;;
    esac
}

# Install macOS dependencies
install_macos_deps() {
    log_info "Installing macOS dependencies..."
    
    # Check if Homebrew is installed
    if ! command_exists brew; then
        log_info "Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    fi
    
    # Install dependencies
    brew install openjdk@11
    brew install android-platform-tools
    brew install tesseract
    brew install opencv
    
    # Set JAVA_HOME
    echo 'export JAVA_HOME=/usr/local/opt/openjdk@11' >> ~/.zshrc
    echo 'export PATH=$JAVA_HOME/bin:$PATH' >> ~/.zshrc
    
    log_success "macOS dependencies installed"
}

# Install Linux dependencies
install_linux_deps() {
    log_info "Installing Linux dependencies..."
    
    case $DISTRO in
        "ubuntu")
            sudo apt-get update
            sudo apt-get install -y \
                openjdk-11-jdk \
                android-tools-adb \
                android-tools-fastboot \
                tesseract-ocr \
                tesseract-ocr-eng \
                libtesseract-dev \
                libgl1-mesa-glx \
                libglib2.0-0 \
                libsm6 \
                libxext6 \
                libxrender-dev \
                libgomp1 \
                build-essential \
                curl \
                wget \
                unzip \
                git
            ;;
        "centos")
            sudo yum update -y
            sudo yum install -y \
                java-11-openjdk-devel \
                tesseract \
                tesseract-langpack-eng \
                mesa-libGL \
                glib2 \
                libSM \
                libXext \
                libXrender \
                libgomp \
                gcc \
                gcc-c++ \
                make \
                curl \
                wget \
                unzip \
                git
            ;;
        *)
            log_warning "Unsupported Linux distribution. Please install dependencies manually"
            ;;
    esac
    
    log_success "Linux dependencies installed"
}

# Install Android SDK
install_android_sdk() {
    log_info "Installing Android SDK..."
    
    ANDROID_HOME="$HOME/Android/Sdk"
    ANDROID_SDK_VERSION="9477386"
    
    # Create Android SDK directory
    mkdir -p "$ANDROID_HOME/cmdline-tools"
    
    # Download and install command line tools
    cd /tmp
    wget -q "https://dl.google.com/android/repository/commandlinetools-linux-${ANDROID_SDK_VERSION}_latest.zip"
    unzip -q "commandlinetools-linux-${ANDROID_SDK_VERSION}_latest.zip"
    mv cmdline-tools "$ANDROID_HOME/cmdline-tools/latest"
    
    # Set environment variables
    export ANDROID_HOME="$ANDROID_HOME"
    export PATH="$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools"
    
    # Add to shell profile
    echo "export ANDROID_HOME=$ANDROID_HOME" >> ~/.bashrc
    echo "export PATH=\$PATH:\$ANDROID_HOME/cmdline-tools/latest/bin:\$ANDROID_HOME/platform-tools" >> ~/.bashrc
    
    # Accept licenses and install components
    yes | sdkmanager --licenses
    sdkmanager "platform-tools" "platforms;android-34" "build-tools;34.0.0"
    
    log_success "Android SDK installed"
}

# Create necessary directories
create_directories() {
    log_info "Creating necessary directories..."
    
    mkdir -p logs
    mkdir -p reports
    mkdir -p screenshots
    mkdir -p data
    mkdir -p temp
    mkdir -p config/device_configs
    mkdir -p config/app_profiles
    
    log_success "Directories created"
}

# Verify installation
verify_installation() {
    log_info "Verifying installation..."
    
    # Check Python
    if command_exists python3; then
        log_success "✓ Python 3 is installed"
    else
        log_error "✗ Python 3 is not installed"
    fi
    
    # Check Node.js
    if command_exists node; then
        log_success "✓ Node.js is installed"
    else
        log_error "✗ Node.js is not installed"
    fi
    
    # Check Appium
    if command_exists appium; then
        log_success "✓ Appium is installed"
    else
        log_error "✗ Appium is not installed"
    fi
    
    # Check Java
    if command_exists java; then
        log_success "✓ Java is installed"
    else
        log_error "✗ Java is not installed"
    fi
    
    # Check ADB
    if command_exists adb; then
        log_success "✓ ADB is installed"
    else
        log_error "✗ ADB is not installed"
    fi
    
    # Run Appium Doctor
    log_info "Running Appium Doctor for Android..."
    appium-doctor --android || log_warning "Some Appium Doctor checks failed"
    
    if [[ "$OS" == "macos" ]]; then
        log_info "Running Appium Doctor for iOS..."
        appium-doctor --ios || log_warning "Some iOS checks failed (normal if Xcode not installed)"
    fi
}

# Main installation function
main() {
    log_info "Starting AI Mobile Automation Framework dependency installation..."
    
    detect_os
    
    # Install dependencies in order
    install_system_deps
    install_python_deps
    install_node_deps
    
    # Install Android SDK (optional, comment out if not needed)
    if [[ "$OS" == "linux" ]]; then
        read -p "Do you want to install Android SDK? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            install_android_sdk
        fi
    fi
    
    create_directories
    verify_installation
    
    log_success "Installation completed!"
    log_info "Next steps:"
    log_info "1. Source your shell profile: source ~/.bashrc (or ~/.zshrc)"
    log_info "2. Start the framework: python -m src.main --server"
    log_info "3. Open browser: http://localhost:5000"
}

# Run main function
main "$@"
