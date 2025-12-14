"""
KANDARI - Main Application Entry Point
Complete TOR Network Monitor with Authentication
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Import authentication module
from auth.auth_system import check_authentication, logout, log_activity

# Page configuration
st.set_page_config(
    page_title="KANDARI - TOR Network Monitor",
    page_icon="assets/kandari_logo.png" if Path("assets/kandari_logo.png").exists() else None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# GLOBAL BLACK BACKGROUND CSS - Applied to ALL pages
st.markdown("""
<style>
    /* PURE BLACK BACKGROUND for entire app */
    .stApp {
        background-color: #000000 !important;
    }
    
    /* Main content */
    .main .block-container {
        background-color: #000000 !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #000000 !important;
    }
    
    /* All text WHITE */
    p, span, div, label {
        color: #ffffff !important;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #60a5fa !important;
    }
</style>
""", unsafe_allow_html=True)

# Check authentication first
check_authentication()

# If authenticated, load main dashboard
if st.session_state.get('authenticated'):
    # Log access
    log_activity(
        st.session_state['username'],
        "dashboard_access",
        {"page": "main"}
    )
    
    # Import and run dashboard
    from dashboard import app as dashboard_app
    dashboard_app.main()
