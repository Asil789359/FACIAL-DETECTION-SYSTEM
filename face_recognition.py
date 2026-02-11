import cv2
import numpy as np
try:
    import tensorflow as tf
    from tensorflow.keras.models import load_model
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    print("TensorFlow not available. Using face_recognition library only.")
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
from imutils import paths
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    print("face_recognition library not available. Please install with: pip install face_recognition")

class FaceRecognitionSystem:
    def __init__(self):
        self.face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.embedding_model = None
        self.known_embeddings = {}
        self.known_names = {}
        self.load_models()
        
    def load_models(self):
        """Load FaceNet model for face embeddings"""
        if not TF_AVAILABLE and not FACE_RECOGNITION_AVAILABLE:
            print("Neither TensorFlow nor face_recognition library is available!")
            print("Please install one of them:")
            print("  pip install tensorflow")
            print("  pip install face_recognition")
            return
            
        try:
            # Try to load FaceNet model
            if TF_AVAILABLE:
                model_path = "models/facenet_keras.h5"
                if os.path.exists(model_path):
                    self.embedding_model = load_model(model_path)
                    print("FaceNet model loaded successfully")
                else:
                    print("FaceNet model not found. Using face_recognition library as fallback.")
        except Exception as e:
            print(f"Error loading FaceNet model: {e}")
            print("Using face_recognition library as fallback.")
    
    def detect_faces(self, image):
        """Detect faces in an image"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.1, 4)
        return faces
    
    def get_face_embedding(self, face_image):
        """Generate face embedding using FaceNet or face_recognition"""
        try:
            if self.embedding_model is not None and TF_AVAILABLE:
                # Using FaceNet
                face_image = cv2.resize(face_image, (160, 160))
                face_image = face_image.astype('float32') / 255.0
                face_image = np.expand_dims(face_image, axis=0)
                embedding = self.embedding_model.predict(face_image)[0]
                return embedding
            elif FACE_RECOGNITION_AVAILABLE:
                # Using face_recognition library as fallback
                rgb_face = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
                face_locations = face_recognition.face_locations(rgb_face)
                if face_locations:
                    face_encodings = face_recognition.face_encodings(rgb_face, face_locations)
                    if face_encodings:
                        return face_encodings[0]
            else:
                print("No face recognition library available for embedding generation")
        except Exception as e:
            print(f"Error generating embedding: {e}")
        return None
    
    def register_face(self, name, face_image):
        """Register a new face"""
        embedding = self.get_face_embedding(face_image)
        if embedding is not None:
            self.known_embeddings[name] = embedding
            self.known_names[name] = name
            self.save_database()
            return True
        return False
    
    def recognize_face(self, face_image, threshold=0.6):
        """Recognize a face"""
        if not self.known_embeddings:
            return "Unknown", 0.0
            
        embedding = self.get_face_embedding(face_image)
        if embedding is None:
            return "Unknown", 0.0
        
        best_match = "Unknown"
        best_similarity = 0.0
        
        for name, known_embedding in self.known_embeddings.items():
            similarity = cosine_similarity([embedding], [known_embedding])[0][0]
            if similarity > best_similarity and similarity > threshold:
                best_similarity = similarity
                best_match = name
        
        return best_match, best_similarity
    
    def save_database(self):
        """Save face database to disk"""
        try:
            with open('data/face_database.pkl', 'wb') as f:
                pickle.dump({
                    'embeddings': self.known_embeddings,
                    'names': self.known_names
                }, f)
        except Exception as e:
            print(f"Error saving database: {e}")
    
    def load_database(self):
        """Load face database from disk"""
        try:
            if os.path.exists('data/face_database.pkl'):
                with open('data/face_database.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.known_embeddings = data.get('embeddings', {})
                    self.known_names = data.get('names', {})
                    print(f"Loaded {len(self.known_embeddings)} registered faces")
        except Exception as e:
            print(f"Error loading database: {e}")
    
    def process_frame(self, frame):
        """Process a video frame for face recognition"""
        faces = self.detect_faces(frame)
        results = []
        
        for (x, y, w, h) in faces:
            face_roi = frame[y:y+h, x:x+w]
            name, confidence = self.recognize_face(face_roi)
            
            results.append({
                'bbox': (x, y, w, h),
                'name': name,
                'confidence': confidence
            })
            
            # Draw rectangle and label
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            label = f"{name}: {confidence:.2f}"
            cv2.putText(frame, label, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return frame, results
