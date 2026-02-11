# Edge AI Facial Recognition Attendance System

A privacy-focused facial recognition attendance system that runs completely locally without any cloud dependencies.

## Features

- **Face Detection**: Real-time face detection using OpenCV
- **Face Embeddings**: FaceNet model for generating face embeddings
- **Recognition System**: Accurate face recognition with local database
- **Attendance Logging**: SQLite database for attendance records
- **Admin Dashboard**: Web interface for managing users and viewing attendance
- **Privacy First**: All processing happens locally, no data leaves the system

## Tech Stack

- **Computer Vision**: OpenCV
- **Face Recognition**: FaceNet model
- **Database**: SQLite
- **Backend**: Flask
- **Frontend**: HTML/CSS/JavaScript

## Installation

1. Install Python 3.8+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the main application:
   ```bash
   python app.py
   ```

2. Open browser to `http://localhost:5000`

## Project Structure

```
facial detection/
├── app.py                 # Main Flask application
├── face_recognition.py    # Face recognition core logic
├── database.py           # Database operations
├── models/               # FaceNet model files
├── data/                 # Database and user data
├── static/               # Static files (CSS, JS)
├── templates/            # HTML templates
└── requirements.txt      # Python dependencies
```

## Privacy Features

- All face processing happens locally
- No cloud API calls
- Face embeddings stored locally in encrypted format
- Optional face image deletion after processing
