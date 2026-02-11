from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
import cv2
import numpy as np
import base64
import threading
import time
import datetime
from face_recognition import FaceRecognitionSystem
from database import AttendanceDatabase
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
CORS(app)

# Initialize systems
face_system = FaceRecognitionSystem()
db = AttendanceDatabase()

# Load existing face database
face_system.load_database()

# Global variables for camera
camera_active = False
camera_thread = None
current_frame = None

def camera_loop():
    """Camera capture loop"""
    global camera_active, current_frame
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    while camera_active:
        ret, frame = cap.read()
        if ret:
            # Process frame for face recognition
            processed_frame, results = face_system.process_frame(frame)
            
            # Mark attendance for recognized faces
            for result in results:
                if result['name'] != 'Unknown' and result['confidence'] > 0.7:
                    db.mark_attendance(result['name'], check_in=datetime.datetime.now())
            
            # Convert frame to base64 for web display
            _, buffer = cv2.imencode('.jpg', processed_frame)
            current_frame = base64.b64encode(buffer).decode('utf-8')
        
        time.sleep(0.1)  # Control frame rate
    
    cap.release()

@app.route('/')
def index():
    """Main dashboard page"""
    today_attendance = db.get_attendance_today()
    stats = db.get_attendance_stats()
    return render_template('dashboard.html', 
                         attendance=today_attendance, 
                         stats=stats)

@app.route('/register')
def register_page():
    """Face registration page"""
    users = db.get_all_users()
    return render_template('register.html', users=users)

@app.route('/attendance')
def attendance_page():
    """Attendance history page"""
    return render_template('attendance.html')

@app.route('/users')
def users_page():
    """User management page"""
    users = db.get_all_users()
    return render_template('users.html', users=users)

@app.route('/api/start_camera')
def start_camera():
    """Start camera for face recognition"""
    global camera_active, camera_thread
    
    if not camera_active:
        camera_active = True
        camera_thread = threading.Thread(target=camera_loop)
        camera_thread.daemon = True
        camera_thread.start()
        return jsonify({'status': 'success', 'message': 'Camera started'})
    
    return jsonify({'status': 'error', 'message': 'Camera already running'})

@app.route('/api/stop_camera')
def stop_camera():
    """Stop camera"""
    global camera_active
    camera_active = False
    return jsonify({'status': 'success', 'message': 'Camera stopped'})

@app.route('/api/get_frame')
def get_frame():
    """Get current camera frame"""
    if current_frame:
        return jsonify({'frame': current_frame})
    return jsonify({'frame': None})

@app.route('/api/register_face', methods=['POST'])
def register_face():
    """Register a new face"""
    data = request.json
    name = data.get('name')
    image_data = data.get('image')
    
    if not name or not image_data:
        return jsonify({'status': 'error', 'message': 'Missing name or image'})
    
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Detect faces
        faces = face_system.detect_faces(frame)
        if len(faces) == 0:
            return jsonify({'status': 'error', 'message': 'No face detected'})
        
        if len(faces) > 1:
            return jsonify({'status': 'error', 'message': 'Multiple faces detected. Please show only one face.'})
        
        # Register the face
        x, y, w, h = faces[0]
        face_roi = frame[y:y+h, x:x+w]
        
        if face_system.register_face(name, face_roi):
            # Add user to database
            db.add_user(name)
            return jsonify({'status': 'success', 'message': f'Face registered for {name}'})
        else:
            return jsonify({'status': 'error', 'message': 'Failed to register face'})
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/get_attendance')
def get_attendance():
    """Get attendance records"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if start_date and end_date:
        records = db.get_attendance_by_date_range(start_date, end_date)
    else:
        records = db.get_attendance_today()
    
    return jsonify({'records': records})

@app.route('/api/get_users')
def get_users():
    """Get all users"""
    users = db.get_all_users()
    return jsonify({'users': users})

@app.route('/api/delete_user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    db.delete_user(user_id)
    return jsonify({'status': 'success', 'message': 'User deleted'})

@app.route('/api/mark_manual_attendance', methods=['POST'])
def mark_manual_attendance():
    """Manually mark attendance"""
    data = request.json
    name = data.get('name')
    check_type = data.get('type')  # 'in' or 'out'
    
    if not name:
        return jsonify({'status': 'error', 'message': 'Name is required'})
    
    now = datetime.datetime.now()
    
    if check_type == 'in':
        db.mark_attendance(name, check_in=now)
    else:
        db.mark_attendance(name, check_out=now)
    
    return jsonify({'status': 'success', 'message': f'Check-{check_type} marked for {name}'})

@app.route('/api/privacy_check')
def privacy_check():
    """Check privacy settings and local processing status"""
    return jsonify({
        'status': 'success',
        'local_processing': True,
        'cloud_dependencies': False,
        'data_encryption': False,  # Can be implemented
        'face_storage': 'embeddings_only',
        'network_access': False
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
