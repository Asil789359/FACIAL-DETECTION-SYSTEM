# Installation Guide

## System Requirements

- Python 3.8 or higher
- Webcam/Camera for face detection
- 4GB+ RAM recommended
- 2GB+ free disk space

## Quick Start

### 1. Install Dependencies

```bash
# Navigate to project directory
cd "facial detection"

# Install Python packages
pip install -r requirements.txt
```

### 2. Run the Application

```bash
# Start the application
python run.py

# Or for development mode
python run.py --debug
```

### 3. Access the Dashboard

Open your browser and go to: http://localhost:5000

## Manual Installation Steps

### Step 1: Install Python
- Download Python 3.8+ from https://python.org
- Make sure to check "Add Python to PATH" during installation

### Step 2: Install System Dependencies

**Windows:**
```bash
# Install Visual C++ Build Tools if not already installed
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
```

**macOS:**
```bash
# Install Xcode command line tools
xcode-select --install

# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install OpenCV dependencies
brew install cmake pkg-config
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3-dev python3-pip
sudo apt install cmake libopenblas-dev liblapack-dev
sudo apt install libx264-dev libavcodec-dev libavformat-dev libswscale-dev
```

### Step 3: Install Python Packages

```bash
# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
# Test OpenCV installation
python -c "import cv2; print('OpenCV version:', cv2.__version__)"

# Test TensorFlow installation
python -c "import tensorflow as tf; print('TensorFlow version:', tf.__version__)"
```

## Troubleshooting

### Common Issues

**1. Camera Not Found**
- Make sure your webcam is connected and not being used by another application
- Check camera permissions in your system settings

**2. OpenCV Installation Error**
```bash
# Try installing OpenCV separately
pip install opencv-python-headless
```

**3. TensorFlow Issues**
```bash
# Install CPU version if GPU version causes problems
pip uninstall tensorflow
pip install tensorflow-cpu
```

**4. Permission Denied Errors**
```bash
# On Linux/macOS, make sure scripts are executable
chmod +x run.py
```

**5. Port Already in Use**
```bash
# Use a different port
python run.py --port 5001
```

### Performance Optimization

**For better performance:**
1. Use SSD storage for the database
2. Ensure sufficient RAM (4GB+ recommended)
3. Close other applications using the camera
4. Use good lighting for face detection

### Privacy Verification

The system includes built-in privacy checks:

```bash
# Run privacy verification
python -c "from privacy_config import privacy_manager; print(privacy_manager.get_privacy_report())"
```

## Development Setup

For development with hot reload:

```bash
# Install development dependencies
pip install flask-cors

# Run with debug mode
python run.py --debug --host 0.0.0.0
```

## Docker Installation (Optional)

```dockerfile
# Create Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "run.py"]
```

```bash
# Build and run
docker build -t face-attendance .
docker run -p 5000:5000 --device=/dev/video0 face-attendance
```

## Next Steps

1. **Register Users**: Go to http://localhost:5000/register to add users
2. **Test Recognition**: Start the camera from the dashboard
3. **View Attendance**: Check attendance records at http://localhost:5000/attendance
4. **Manage Users**: Add/edit users at http://localhost:5000/users

## Support

For issues:
1. Check the troubleshooting section above
2. Review system logs in `data/logs/`
3. Verify all dependencies are installed correctly
4. Ensure camera permissions are granted

## Security Notes

- All processing happens locally - no data leaves your system
- Face embeddings are stored in encrypted format
- Camera access is required only during operation
- No internet connection needed for basic functionality
