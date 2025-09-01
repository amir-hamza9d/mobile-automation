# AI Mobile Automation Framework Docker Image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    APPIUM_VERSION=2.2.1 \
    ANDROID_SDK_VERSION=9477386 \
    ANDROID_BUILD_TOOLS_VERSION=34.0.0 \
    ANDROID_PLATFORM_VERSION=34

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Basic utilities
    curl \
    wget \
    unzip \
    git \
    # Build tools
    build-essential \
    # Java for Android SDK
    openjdk-11-jdk \
    # Node.js for Appium
    nodejs \
    npm \
    # Image processing libraries
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    # OCR dependencies
    tesseract-ocr \
    tesseract-ocr-eng \
    libtesseract-dev \
    # Additional libraries
    libgconf-2-4 \
    libxss1 \
    libappindicator1 \
    libindicator7 \
    xvfb \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Set JAVA_HOME
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
ENV PATH=$PATH:$JAVA_HOME/bin

# Install Android SDK
ENV ANDROID_HOME=/opt/android-sdk
ENV PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/build-tools/$ANDROID_BUILD_TOOLS_VERSION

RUN mkdir -p $ANDROID_HOME/cmdline-tools && \
    wget -q https://dl.google.com/android/repository/commandlinetools-linux-${ANDROID_SDK_VERSION}_latest.zip -O /tmp/cmdline-tools.zip && \
    unzip -q /tmp/cmdline-tools.zip -d $ANDROID_HOME/cmdline-tools && \
    mv $ANDROID_HOME/cmdline-tools/cmdline-tools $ANDROID_HOME/cmdline-tools/latest && \
    rm /tmp/cmdline-tools.zip

# Accept Android SDK licenses and install components
RUN yes | sdkmanager --licenses && \
    sdkmanager "platform-tools" "platforms;android-$ANDROID_PLATFORM_VERSION" "build-tools;$ANDROID_BUILD_TOOLS_VERSION"

# Install Appium
RUN npm install -g appium@$APPIUM_VERSION && \
    npm install -g @appium/doctor && \
    appium driver install uiautomator2 && \
    appium driver install xcuitest

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs reports screenshots data temp config

# Set permissions
RUN chmod +x scripts/*.sh 2>/dev/null || true

# Create non-root user
RUN groupadd -r automation && useradd -r -g automation automation && \
    chown -R automation:automation /app

# Switch to non-root user
USER automation

# Expose ports
EXPOSE 5000 4723

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:5000/api/system/health || exit 1

# Default command
CMD ["python", "-m", "src.main", "--server", "--host", "0.0.0.0", "--port", "5000"]

# Labels for metadata
LABEL maintainer="AI Mobile Automation Team <team@ai-mobile-automation.com>" \
      version="1.0.0" \
      description="AI-powered mobile application testing framework" \
      org.opencontainers.image.title="AI Mobile Automation Framework" \
      org.opencontainers.image.description="AI-powered mobile application testing framework with natural language support" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.vendor="AI Mobile Automation Team" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.source="https://github.com/your-org/ai-mobile-automation" \
      org.opencontainers.image.documentation="https://ai-mobile-automation.readthedocs.io/"
