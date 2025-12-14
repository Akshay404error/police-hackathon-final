"""
KANDARI - Authentication System
Login/Signup with Face Verification and Activity Logging
Organized data storage in data/ folder
"""

import streamlit as st
import json
import hashlib
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import base64
import io

# Data directories
DATA_DIR = Path("data")
USERS_DIR = DATA_DIR / "users"
PHOTOS_DIR = DATA_DIR / "photos"
ACTIVITY_DIR = DATA_DIR / "activity_logs"

# Ensure directories exist
USERS_DIR.mkdir(parents=True, exist_ok=True)
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
ACTIVITY_DIR.mkdir(parents=True, exist_ok=True)

# Files
USERS_FILE = USERS_DIR / "users.json"
ACTIVITY_LOG_FILE = ACTIVITY_DIR / "user_activity.json"


def log_activity(username, action, details=None):
    """Log user activity to JSON file."""
    activity = {
        "timestamp": datetime.now().isoformat(),
        "username": username,
        "action": action,
        "details": details or {}
    }
    
    # Load existing logs
    logs = []
    if ACTIVITY_LOG_FILE.exists():
        with open(ACTIVITY_LOG_FILE, 'r') as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    
    # Append new activity
    logs.append(activity)
    
    # Save logs
    with open(ACTIVITY_LOG_FILE, 'w') as f:
        json.dump(logs, f, indent=2)


def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def load_users():
    """Load users from JSON file."""
    if USERS_FILE.exists():
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_users(users):
    """Save users to JSON file."""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def save_user_photo(username, uploaded_image):
    """Save user photo to data/photos folder."""
    try:
        # Convert to PIL Image
        image = Image.open(uploaded_image)
        
        # Save as PNG
        photo_path = PHOTOS_DIR / f"{username}.png"
        image.save(photo_path)
        
        return str(photo_path)
    except Exception as e:
        st.error(f"Failed to save photo: {e}")
        return None


def verify_face(uploaded_image):
    """Simple face verification using OpenCV."""
    try:
        # Convert uploaded file to image
        image = Image.open(uploaded_image)
        img_array = np.array(image)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Load face cascade
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        return len(faces) > 0
    except Exception as e:
        st.error(f"Face verification error: {e}")
        return False


def login_page():
    """Display login page with BLACK background."""
    
    # BLACK BACKGROUND CSS
    st.markdown("""
    <style>
        /* BLACK BACKGROUND for entire app */
        .stApp {
            background-color: #000000 !important;
        }
        
        /* Login container */
        .login-container {
            max-width: 500px;
            margin: 50px auto;
            padding: 2rem;
            background: #1a1a1a;
            border-radius: 15px;
            border: 2px solid #60a5fa;
            box-shadow: 0 10px 30px rgba(96, 165, 250, 0.3);
        }
        
        /* Title */
        .login-title {
            text-align: center;
            color: #60a5fa;
            font-size: 3rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
            text-shadow: 0 0 20px rgba(96, 165, 250, 0.5);
        }
        
        /* Subtitle */
        .login-subtitle {
            text-align: center;
            color: #ffffff;
            font-size: 1.2rem;
            margin-bottom: 2rem;
        }
        
        /* All text WHITE */
        p, span, div, label, .stMarkdown {
            color: #ffffff !important;
        }
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {
            color: #60a5fa !important;
        }
        
        /* Input fields */
        .stTextInput>div>div>input {
            background-color: #2a2a2a !important;
            color: #ffffff !important;
            border: 1px solid #60a5fa !important;
        }
        
        /* Buttons */
        .stButton>button {
            background-color: #60a5fa !important;
            color: #000000 !important;
            font-weight: bold;
            border: none;
            width: 100%;
        }
        
        .stButton>button:hover {
            background-color: #3b82f6 !important;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #1a1a1a;
        }
        
        .stTabs [data-baseweb="tab"] {
            color: #ffffff !important;
        }
        
        /* Success/Error messages */
        .stSuccess {
            background-color: #1a3d1a;
            color: #4ade80 !important;
        }
        
        .stError {
            background-color: #3d1a1a;
            color: #f87171 !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    st.markdown('<h1 class="login-title">KANDARI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="login-subtitle">TOR Network Monitor & Trace System</p>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.markdown("### Login to Your Account")
        
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        st.markdown("#### Face Verification")
        uploaded_face = st.camera_input("Take a photo for face verification")
        
        if st.button("Login", use_container_width=True):
            if not username or not password:
                st.error("Please enter username and password")
            elif not uploaded_face:
                st.error("Please provide face verification")
            else:
                # Verify face
                if not verify_face(uploaded_face):
                    st.error("Face verification failed. No face detected.")
                    log_activity(username, "login_failed", {"reason": "face_verification_failed"})
                else:
                    # Check credentials
                    users = load_users()
                    if username in users and users[username]['password'] == hash_password(password):
                        st.session_state['authenticated'] = True
                        st.session_state['username'] = username
                        log_activity(username, "login_success", {"method": "password_and_face"})
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                        log_activity(username, "login_failed", {"reason": "invalid_credentials"})
    
    with tab2:
        st.markdown("### Create New Account")
        
        new_username = st.text_input("Username", key="signup_username")
        new_password = st.text_input("Password", type="password", key="signup_password")
        confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm")
        email = st.text_input("Email")
        full_name = st.text_input("Full Name")
        
        st.markdown("#### Face Verification")
        signup_face = st.camera_input("Take a photo for account verification")
        
        if st.button("Create Account", use_container_width=True):
            if not all([new_username, new_password, confirm_password, email, full_name]):
                st.error("Please fill all fields")
            elif new_password != confirm_password:
                st.error("Passwords do not match")
            elif not signup_face:
                st.error("Please provide face verification")
            else:
                # Verify face
                if not verify_face(signup_face):
                    st.error("Face verification failed. No face detected.")
                else:
                    users = load_users()
                    if new_username in users:
                        st.error("Username already exists")
                    else:
                        # Save photo
                        photo_path = save_user_photo(new_username, signup_face)
                        
                        # Create new user
                        users[new_username] = {
                            "password": hash_password(new_password),
                            "email": email,
                            "full_name": full_name,
                            "created_at": datetime.now().isoformat(),
                            "face_verified": True,
                            "photo_path": photo_path
                        }
                        save_users(users)
                        log_activity(new_username, "account_created", {
                            "email": email,
                            "full_name": full_name
                        })
                        st.success("Account created successfully! Please login.")
    
    st.markdown('</div>', unsafe_allow_html=True)


def logout():
    """Logout user."""
    if 'username' in st.session_state:
        log_activity(st.session_state['username'], "logout")
    st.session_state['authenticated'] = False
    st.session_state['username'] = None
    st.rerun()


def check_authentication():
    """Check if user is authenticated."""
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
    
    if not st.session_state['authenticated']:
        login_page()
        st.stop()
