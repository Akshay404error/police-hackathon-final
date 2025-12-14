"""
KANDARI - Authentication System
Login/Signup with Face Verification and Activity Logging
"""

import streamlit as st
import json
import hashlib
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import io

# Activity log file
ACTIVITY_LOG_FILE = "logs/user_activity.json"
USERS_FILE = "data/users.json"

# Ensure directories exist
Path("logs").mkdir(exist_ok=True)
Path("data").mkdir(exist_ok=True)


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
    if Path(ACTIVITY_LOG_FILE).exists():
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
    if Path(USERS_FILE).exists():
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_users(users):
    """Save users to JSON file."""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def verify_face(uploaded_image):
    """
    Simple face verification using OpenCV.
    Returns True if face detected, False otherwise.
    """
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
    """Display login page."""
    st.markdown("""
    <style>
        .login-container {
            max-width: 500px;
            margin: 0 auto;
            padding: 2rem;
            background: linear-gradient(135deg, #1a1d24 0%, #2d3748 100%);
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }
        .login-title {
            text-align: center;
            color: #4a9eff;
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 1rem;
        }
        .login-subtitle {
            text-align: center;
            color: #a0aec0;
            margin-bottom: 2rem;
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
                        # Create new user
                        users[new_username] = {
                            "password": hash_password(new_password),
                            "email": email,
                            "full_name": full_name,
                            "created_at": datetime.now().isoformat(),
                            "face_verified": True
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
