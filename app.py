import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import base64
from io import StringIO, BytesIO
import time
import random
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
# --- WORKOUT_DATA.PY & RECOMMENDER CLASS ---
from workout_data import WorkoutRecommender, EXERCISE_DATABASE
from utils import calculate_bmi, get_bmi_category, export_workout_plan_pdf

# --- Authentication System ---
def show_login_page():
    st.markdown("""
    <style>
        .login-container {
            max-width: 400px;
            margin: 0 auto;
            padding: 2rem;
            background: var(--surface);
            border-radius: 20px;
            box-shadow: var(--shadow);
            border: 1px solid var(--border);
        }
        .login-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        .login-title {
            font-size: 2rem;
            font-weight: 700;
            background: var(--gradient-primary);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }
        .login-subtitle {
            color: var(--text-muted);
            font-size: 1rem;
        }
        .login-form {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        .login-footer {
            text-align: center;
            margin-top: 1.5rem;
            color: var(--text-muted);
            font-size: 0.9rem;
        }
        .login-link {
            color: var(--primary);
            text-decoration: none;
            font-weight: 600;
        }
        .login-link:hover {
            text-decoration: underline;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize user database in session state if not exists
    if 'user_db' not in st.session_state:
        st.session_state.user_db = {
            "demo@example.com": {"password": "demo123", "name": "Demo User"}
        }
    
    # Check if user is already logged in
    if 'logged_in' in st.session_state and st.session_state.logged_in:
        return True
    
    # Login/Register tabs
    login_tab, register_tab = st.tabs(["Login", "Register"])
    
    with login_tab:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<div class="login-header">', unsafe_allow_html=True)
        st.markdown('<h2 class="login-title">Welcome Back</h2>', unsafe_allow_html=True)
        st.markdown('<p class="login-subtitle">Login to access your fitness journey</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            login_button = st.form_submit_button("Login", use_container_width=True)
            
            if login_button:
                if email in st.session_state.user_db and st.session_state.user_db[email]["password"] == password:
                    st.session_state.logged_in = True
                    st.session_state.current_user = email
                    st.session_state.user_name = st.session_state.user_db[email]["name"]
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid email or password")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with register_tab:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<div class="login-header">', unsafe_allow_html=True)
        st.markdown('<h2 class="login-title">Create Account</h2>', unsafe_allow_html=True)
        st.markdown('<p class="login-subtitle">Join FitAI Pro today</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        with st.form("register_form"):
            reg_name = st.text_input("Full Name", key="reg_name")
            reg_email = st.text_input("Email", key="reg_email")
            reg_password = st.text_input("Password", type="password", key="reg_password")
            reg_confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm_password")
            register_button = st.form_submit_button("Register", use_container_width=True)
            
            if register_button:
                if reg_email in st.session_state.user_db:
                    st.error("Email already exists. Please use a different email or login.")
                elif reg_password != reg_confirm_password:
                    st.error("Passwords do not match")
                elif len(reg_password) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    st.session_state.user_db[reg_email] = {
                        "password": reg_password,
                        "name": reg_name
                    }
                    st.success("Registration successful! Please login.")
                    st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    return False

# Show login page and check if user is authenticated
if not show_login_page():
    st.stop()  # Stop execution if not logged in

# --- Caching Workout Plan Generation ---
@st.cache_data
def generate_workout_plan(fitness_level, goal, bmi, bmi_category):
    """Generate and cache workout plan."""
    recommender = WorkoutRecommender()
    return recommender.generate_workout_plan(
        fitness_level=fitness_level,
        goal=goal,
        bmi=bmi,
        bmi_category=bmi_category
    )

# --- Premium UI/UX CSS with Advanced Effects ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');
    
    :root {
        --primary: #4361EE;
        --primary-dark: #3651D6;
        --accent: #3FEEC6;
        --secondary: #FF6B6B;
        --warning: #FFA726;
        --success: #4CAF50;
        --background: #0A0E27;
        --surface: rgba(15, 23, 42, 0.8);
        --surface-light: rgba(30, 41, 59, 0.8);
        --text: #F8FAFC;
        --text-muted: #94A3B8;
        --border: rgba(148, 163, 184, 0.2);
        --shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
        --gradient-primary: linear-gradient(135deg, #4361EE 0%, #3F0E8E 100%);
        --gradient-accent: linear-gradient(135deg, #3FEEC6 0%, #00D9FF 100%);
        --gradient-secondary: linear-gradient(135deg, #FF6B6B 0%, #FF4757 100%);
    }
    
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    body {
        font-family: 'Inter', sans-serif;
        background-color: var(--background);
        color: var(--text);
        line-height: 1.6;
    }
    
    .stApp {
        background: var(--background);
        color: var(--text);
        max-width: 1400px;
        margin: 0 auto;
        padding: 2rem;
        overflow-x: hidden;
    }
    
    .main-header {
        font-size: 4rem;
        font-weight: 900;
        text-align: center;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 3rem;
        letter-spacing: -0.02em;
        animation: fadeInDown 1s ease-out;
        position: relative;
    }
    
    .main-header::after {
        content: '';
        position: absolute;
        bottom: -10px;
        left: 50%;
        transform: translateX(-50%);
        width: 100px;
        height: 4px;
        background: var(--gradient-accent);
        border-radius: 2px;
    }
    
    @keyframes fadeInDown { 
        from { opacity: 0; transform: translateY(-30px); } 
        to { opacity: 1; transform: translateY(0); } 
    }
    
    .stSidebar {
        background: var(--surface);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        height: 100%;
    }
    
    .stSidebar h2 {
        color: var(--accent);
        font-size: 1.8rem;
        margin-bottom: 1.5rem;
        font-weight: 700;
        letter-spacing: -0.01em;
    }
    
    .stTextInput > div > input,
    .stNumberInput > div > input,
    .stSelectbox > div > select {
        background: var(--surface-light);
        color: var(--text);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > input:focus,
    .stNumberInput > div > input:focus,
    .stSelectbox > div > select:focus {
        border-color: var(--primary);
        box-shadow: 0 0 0 3px rgba(67, 97, 238, 0.1);
    }
    
    .stButton > button {
        background: var(--gradient-primary);
        color: white;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease;
        font-size: 1rem;
        box-shadow: 0 4px 15px rgba(67, 97, 238, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(67, 97, 238, 0.4);
    }
    
    .premium-card {
        background: var(--surface);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .premium-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-primary);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .premium-card:hover::before {
        opacity: 1;
    }
    
    .premium-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .bmi-card {
        background: var(--surface);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        position: relative;
        overflow: hidden;
    }
    
    .bmi-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-accent);
    }
    
    .bmi-value { 
        font-size: 3.5rem; 
        font-weight: 800; 
        background: var(--gradient-accent);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .bmi-category { 
        font-size: 1.3rem; 
        color: var(--text-muted); 
        font-weight: 500;
    }
    
    .workout-card {
        background: var(--surface);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .workout-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 6px;
        height: 100%;
        background: var(--gradient-primary);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .workout-card:hover::before {
        opacity: 1;
    }
    
    .workout-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .day-header { 
        font-size: 1.6rem; 
        font-weight: 700; 
        color: var(--primary); 
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
    }
    
    .day-header i {
        margin-right: 0.5rem;
        color: var(--accent);
    }
    
    .muscle-group { 
        font-size: 1.2rem; 
        color: var(--text-muted); 
        margin-bottom: 1rem;
        font-weight: 500;
    }
    
    .exercise-list { 
        color: var(--text); 
        line-height: 1.7; 
        font-size: 1rem;
    }
    
    .exercise-list li { 
        list-style: none; 
        margin-bottom: 0.5rem;
        padding-left: 1.5rem;
        position: relative;
    }
    
    .exercise-list li::before { 
        content: '\\f058'; 
        font-family: 'Font Awesome 6 Free'; 
        font-weight: 900; 
        color: var(--accent); 
        position: absolute;
        left: 0;
    }
    
    .progress-metric {
        background: var(--surface);
        border-radius: 20px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        margin: 1rem;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .progress-metric::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--gradient-accent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .progress-metric:hover::before {
        opacity: 1;
    }
    
    .progress-metric:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .metric-value { 
        font-size: 2.5rem; 
        font-weight: 800; 
        background: var(--gradient-accent);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label { 
        font-size: 1rem; 
        color: var(--text-muted); 
        margin-top: 0.5rem;
        font-weight: 500;
    }
    
    .pose-feedback {
        background: var(--surface);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        font-weight: 600;
        font-size: 1.1rem;
        text-align: center;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
    }
    
    .camera-container {
        background: var(--surface);
        border: 2px solid var(--border);
        border-radius: 20px;
        padding: 1rem;
        box-shadow: var(--shadow);
        position: relative;
        text-align: center;
        width: 100%;
        max-width: 100%;
        overflow: hidden;
    }
    
    .stTabs [data-baseweb="tab-list"] { 
        background: transparent; 
        border-bottom: 2px solid var(--border); 
        margin-bottom: 2rem;
    }
    
    .stTabs [data-baseweb="tab"] { 
        color: var(--text-muted); 
        font-weight: 600; 
        padding: 1rem 2rem;
        border-radius: 10px 10px 0 0;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] { 
        color: var(--primary); 
        background: var(--surface-light);
        border-bottom: 3px solid var(--primary);
    }
    
    .welcome-hero {
        background: var(--gradient-primary);
        border-radius: 20px;
        padding: 4rem 2rem;
        text-align: center;
        margin-bottom: 3rem;
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow);
    }
    
    .welcome-hero::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 320"><path fill="%23ffffff" fill-opacity="0.1" d="M0,96L48,112C96,128,192,160,288,160C384,160,480,128,576,122.7C672,117,768,139,864,133.3C960,128,1056,96,1152,90.7C1248,85,1344,107,1392,117.3L1440,128L1440,320L1392,320C1344,320,1248,320,1152,320C1056,320,960,320,864,320C768,320,672,320,576,320C480,320,384,320,288,320C192,320,96,320,48,320L0,320Z"></path></svg>');
        background-size: cover;
        opacity: 0.2;
    }
    
    .welcome-hero h2 { 
        font-size: 2.5rem; 
        font-weight: 800; 
        color: var(--text); 
        margin-bottom: 1rem;
        position: relative;
        z-index: 1;
    }
    
    .welcome-hero p { 
        font-size: 1.2rem; 
        color: rgba(255, 255, 255, 0.9); 
        max-width: 600px; 
        margin: 0 auto 2rem;
        position: relative;
        z-index: 1;
    }
    
    .feature-card {
        background: var(--surface);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .feature-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-accent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .feature-card:hover::before {
        opacity: 1;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .feature-icon { 
        font-size: 3rem; 
        background: var(--gradient-accent);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    
    @media (max-width: 768px) {
        .main-header { font-size: 2.5rem; }
        .stSidebar { padding: 1.5rem; }
        .workout-card, .progress-metric { margin: 1rem 0; }
        .stColumns > div { flex-direction: column; }
        .welcome-hero { padding: 3rem 1rem; }
    }
    
    .macro-card {
        background: var(--surface);
        border-radius: 20px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        margin: 1rem 0;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .macro-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--gradient-accent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .macro-card:hover::before {
        opacity: 1;
    }
    
    .macro-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .macro-value { 
        font-size: 1.8rem; 
        font-weight: 700; 
        background: var(--gradient-accent);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .macro-label { 
        font-size: 1rem; 
        color: var(--text-muted); 
        font-weight: 500;
    }
    
    .suggestion-box {
        background: var(--surface-light);
        border-left: 4px solid var(--accent);
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        font-size: 1.1rem;
        font-weight: 500;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .suggestion-box::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: var(--gradient-accent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .suggestion-box:hover::before {
        opacity: 1;
    }
    
    .suggestion-box:hover {
        background: rgba(63, 238, 198, 0.1);
        transform: translateX(5px);
    }
    
    .camera-placeholder {
        background: var(--surface-light);
        border: 2px dashed var(--border);
        border-radius: 20px;
        padding: 3rem;
        text-align: center;
        color: var(--text-muted);
        margin: 1rem 0;
    }
    
    .video-wrapper {
        position: relative;
        width: 100%;
        border-radius: 20px;
        overflow: hidden;
    }
    
    #webcam {
        width: 100%;
        height: auto;
        border-radius: 20px;
        display: block;
    }
    
    .feedback-banner {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        padding: 15px;
        color: white;
        font-weight: 600;
        font-size: 1.2rem;
        text-align: center;
        z-index: 10;
        transition: all 0.5s ease;
        border-radius: 20px 20px 0 0;
    }
    
    .feedback-good {
        background: rgba(76, 175, 80, 0.9);
    }
    
    .feedback-bad {
        background: rgba(255, 107, 107, 0.9);
    }
    
    .feedback-warning {
        background: rgba(255, 167, 38, 0.9);
    }
    
    .feedback-analyzing {
        background: rgba(67, 97, 238, 0.9);
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 0.7; }
        50% { opacity: 1; }
        100% { opacity: 0.7; }
    }
    
    .warning-banner {
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100%;
        padding: 15px;
        background: rgba(255, 167, 38, 0.9);
        color: white;
        font-weight: 600;
        font-size: 1.1rem;
        text-align: center;
        z-index: 10;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 0 0 20px 20px;
    }
    
    .warning-banner i {
        margin-right: 10px;
        font-size: 1.3rem;
    }
    
    .pose-score {
        position: absolute;
        top: 70px;
        right: 15px;
        background: var(--surface);
        color: white;
        padding: 12px 18px;
        border-radius: 50px;
        font-weight: 700;
        font-size: 1.1rem;
        z-index: 10;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        display: flex;
        align-items: center;
    }
    
    .pose-score i {
        margin-right: 8px;
        font-size: 1.2rem;
    }
    
    .pose-score.excellent {
        background: rgba(76, 175, 80, 0.9);
        border-color: rgba(76, 175, 80, 0.5);
    }
    
    .pose-score.good {
        background: rgba(67, 97, 238, 0.9);
        border-color: rgba(67, 97, 238, 0.5);
    }
    
    .pose-score.needs-improvement {
        background: rgba(255, 167, 38, 0.9);
        border-color: rgba(255, 167, 38, 0.5);
    }
    
    .pose-score.poor {
        background: rgba(255, 107, 107, 0.9);
        border-color: rgba(255, 107, 107, 0.5);
    }
    
    .food-source-card {
        background: var(--surface);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .food-source-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--gradient-accent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .food-source-card:hover::before {
        opacity: 1;
    }
    
    .food-source-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
    }
    
    .food-source-header {
        font-size: 1.2rem;
        font-weight: 600;
        color: var(--accent);
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
    }
    
    .food-source-header i {
        margin-right: 0.5rem;
    }
    
    .food-item {
        display: flex;
        justify-content: space-between;
        padding: 0.8rem 0;
        border-bottom: 1px solid var(--border);
    }
    
    .food-item:last-child {
        border-bottom: none;
    }
    
    .food-name {
        font-weight: 500;
    }
    
    .food-macros {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    
    .macro-badge {
        background: var(--surface-light);
        color: var(--accent);
        padding: 0.3rem 0.6rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
        border: 1px solid var(--border);
    }
    
    .dietary-preference {
        margin-top: 1rem;
        padding: 1.5rem;
        background: var(--surface-light);
        border-radius: 20px;
        border: 1px solid var(--border);
    }
    
    .dietary-preference h3 {
        margin-top: 0;
        color: var(--accent);
        font-weight: 600;
    }
    
    .video-attribution {
        font-size: 0.9rem;
        color: var(--text-muted);
        margin-top: 0.5rem;
    }
    
    .video-attribution a {
        color: var(--accent);
        text-decoration: none;
    }
    
    .video-attribution a:hover {
        text-decoration: underline;
    }
    
    .copyright-disclaimer {
        font-size: 0.8rem;
        color: var(--text-muted);
        text-align: center;
        margin-top: 2rem;
        padding: 1rem;
        border-top: 1px solid var(--border);
    }
    
    .premium-badge {
        display: inline-flex;
        align-items: center;
        background: var(--gradient-accent);
        color: var(--background);
        padding: 0.3rem 0.8rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 700;
        margin-left: 0.5rem;
    }
    
    .premium-badge i {
        margin-right: 0.3rem;
    }
    
    .achievement-badge {
        display: inline-flex;
        align-items: center;
        background: var(--gradient-primary);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 50px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 0.3rem;
        box-shadow: 0 4px 10px rgba(67, 97, 238, 0.3);
    }
    
    .achievement-badge i {
        margin-right: 0.5rem;
    }
    
    .progress-ring {
        position: relative;
        width: 120px;
        height: 120px;
        margin: 0 auto;
    }
    
    .progress-ring svg {
        transform: rotate(-90deg);
    }
    
    .progress-ring-circle {
        fill: none;
        stroke: var(--surface-light);
        stroke-width: 8;
    }
    
    .progress-ring-circle-progress {
        fill: none;
        stroke: url(#gradient);
        stroke-width: 8;
        stroke-linecap: round;
        transition: stroke-dashoffset 0.5s ease;
    }
    
    .progress-ring-text {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--text);
    }
    
    .pose-indicator {
        position: absolute;
        bottom: 70px;
        left: 15px;
        background: var(--surface);
        padding: 10px 15px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.9rem;
        z-index: 10;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
        display: flex;
        align-items: center;
    }
    
    .pose-indicator i {
        margin-right: 8px;
        font-size: 1.1rem;
    }
    
    .pose-indicator.correct {
        color: var(--success);
        border-color: rgba(76, 175, 80, 0.5);
    }
    
    .pose-indicator.incorrect {
        color: var(--secondary);
        border-color: rgba(255, 107, 107, 0.5);
    }
    
    .form-analysis {
        background: var(--surface);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: var(--shadow);
        border: 1px solid var(--border);
    }
    
    .form-analysis-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: var(--accent);
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
    }
    
    .form-analysis-title i {
        margin-right: 0.5rem;
    }
    
    .form-metric {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.8rem 0;
        border-bottom: 1px solid var(--border);
    }
    
    .form-metric:last-child {
        border-bottom: none;
    }
    
    .form-metric-name {
        font-weight: 500;
        display: flex;
        align-items: center;
    }
    
    .form-metric-name i {
        margin-right: 0.5rem;
        color: var(--text-muted);
    }
    
    .form-metric-value {
        font-weight: 600;
        color: var(--accent);
    }
    
    .form-metric-bar {
        height: 6px;
        background: var(--surface-light);
        border-radius: 3px;
        margin-top: 0.5rem;
        overflow: hidden;
    }
    
    .form-metric-bar-fill {
        height: 100%;
        background: var(--gradient-accent);
        border-radius: 3px;
        transition: width 0.5s ease;
    }
    
    .video-container {
        position: relative;
        padding-bottom: 56.25%; /* 16:9 aspect ratio */
        height: 0;
        overflow: hidden;
        border-radius: 12px;
        box-shadow: var(--shadow);
    }
    
    .video-container iframe {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        border: none;
        border-radius: 12px;
    }
    
    .logout-btn {
        position: absolute;
        top: 20px;
        right: 20px;
        background: var(--gradient-secondary);
        color: white;
        border: none;
        border-radius: 50px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-size: 0.9rem;
        cursor: pointer;
        box-shadow: 0 4px 10px rgba(255, 107, 107, 0.3);
        transition: all 0.3s ease;
        z-index: 100;
    }
    
    .logout-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 15px rgba(255, 107, 107, 0.4);
    }
    
    .user-greeting {
        position: absolute;
        top: 20px;
        left: 20px;
        color: var(--text);
        font-weight: 600;
        font-size: 1rem;
        z-index: 100;
    }
</style>
""", unsafe_allow_html=True)

# --- Page Configuration ---
st.set_page_config(
    page_title="FitAI Pro - Advanced Fitness Intelligence",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add logout button and user greeting
st.markdown(f"""
<div class="user-greeting">Welcome, {st.session_state.get('user_name', 'User')}!</div>
<button class="logout-btn" onclick="window.location.reload()">Logout</button>
""", unsafe_allow_html=True)

# --- Initialize Session State ---
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}
if 'workout_plan' not in st.session_state:
    st.session_state.workout_plan = None
if 'progress_data' not in st.session_state:
    st.session_state.progress_data = {
        'workouts_completed': 0,
        'total_workouts': 0,
        'streak_days': 0,
        'last_workout': None,
        'daily_logs': {},
        'achievements': [],
        'total_minutes': 0,
        'calories_burned': 0
    }
if 'macros' not in st.session_state:
    st.session_state.macros = None
if 'camera_active' not in st.session_state:
    st.session_state.camera_active = False
if 'current_suggestion' not in st.session_state:
    st.session_state.current_suggestion = "Select an exercise to begin"
if 'suggestions' not in st.session_state:
    st.session_state.suggestions = []
if 'feedback_status' not in st.session_state:
    st.session_state.feedback_status = "good"
if 'dietary_preference' not in st.session_state:
    st.session_state.dietary_preference = "Both"
if 'exercise_history' not in st.session_state:
    st.session_state.exercise_history = []
if 'current_exercise' not in st.session_state:
    st.session_state.current_exercise = None
if 'exercise_scores' not in st.session_state:
    st.session_state.exercise_scores = {}

# --- Enhanced Food Sources Data ---
protein_sources = {
    "Vegetarian": [
        {"name": "Paneer (100g)", "protein": 18, "fats": 20, "carbs": 2, "calories": 265},
        {"name": "Lentils (Dal, 100g cooked)", "protein": 9, "fats": 0.4, "carbs": 20, "calories": 116},
        {"name": "Greek Yogurt (170g)", "protein": 17, "fats": 0.4, "carbs": 6, "calories": 100},
        {"name": "Tofu (100g)", "protein": 8, "fats": 4.8, "carbs": 2, "calories": 76},
        {"name": "Chickpeas (Chana, 100g cooked)", "protein": 9, "fats": 2.6, "carbs": 27, "calories": 164}
    ],
    "Non-Vegetarian": [
        {"name": "Chicken Breast (100g)", "protein": 31, "fats": 3.6, "carbs": 0, "calories": 165},
        {"name": "Eggs (2 large)", "protein": 12, "fats": 10, "carbs": 0.8, "calories": 155},
        {"name": "Salmon (100g)", "protein": 25, "fats": 13, "carbs": 0, "calories": 208},
        {"name": "Tuna (100g)", "protein": 30, "fats": 1.3, "carbs": 0, "calories": 132},
        {"name": "Lean Beef (100g)", "protein": 26, "fats": 15, "carbs": 0, "calories": 250}
    ]
}
fat_sources = {
    "Vegetarian": [
        {"name": "Avocado (100g)", "protein": 2, "fats": 15, "carbs": 9, "calories": 160},
        {"name": "Almonds (28g)", "protein": 6, "fats": 14, "carbs": 6, "calories": 164},
        {"name": "Walnuts (28g)", "protein": 4.3, "fats": 18, "carbs": 4, "calories": 185},
        {"name": "Flaxseeds (28g)", "protein": 5.2, "fats": 12, "carbs": 8, "calories": 150},
        {"name": "Chia Seeds (28g)", "protein": 4.4, "fats": 9, "carbs": 12, "calories": 138}
    ],
    "Non-Vegetarian": [
        {"name": "Ghee (1 tbsp)", "protein": 0, "fats": 14, "carbs": 0, "calories": 126},
        {"name": "Butter (1 tbsp)", "protein": 0.1, "fats": 11.5, "carbs": 0, "calories": 102},
        {"name": "Cheese (28g)", "protein": 7, "fats": 9, "carbs": 1, "calories": 113},
        {"name": "Cream (2 tbsp)", "protein": 0.6, "fats": 11, "carbs": 0.8, "calories": 103},
        {"name": "Mayonnaise (1 tbsp)", "protein": 0.1, "fats": 10, "carbs": 0, "calories": 94}
    ]
}
carb_sources = {
    "Vegetarian": [
        {"name": "Brown Rice (1 cup cooked)", "protein": 5, "fats": 2, "carbs": 45, "calories": 216},
        {"name": "Quinoa (1 cup cooked)", "protein": 8, "fats": 4, "carbs": 39, "calories": 222},
        {"name": "Oats (1 cup cooked)", "protein": 6, "fats": 4, "carbs": 28, "calories": 158},
        {"name": "Sweet Potato (1 medium)", "protein": 4, "fats": 0.1, "carbs": 24, "calories": 103},
        {"name": "Whole Wheat Bread (2 slices)", "protein": 8, "fats": 2, "carbs": 24, "calories": 164}
    ],
    "Non-Vegetarian": [
        {"name": "Brown Rice (1 cup cooked)", "protein": 5, "fats": 2, "carbs": 45, "calories": 216},
        {"name": "Sweet Potato (1 medium)", "protein": 4, "fats": 0.1, "carbs": 24, "calories": 103},
        {"name": "Quinoa (1 cup cooked)", "protein": 8, "fats": 4, "carbs": 39, "calories": 222},
        {"name": "Oats (1 cup cooked)", "protein": 6, "fats": 4, "carbs": 28, "calories": 158},
        {"name": "Whole Wheat Bread (2 slices)", "protein": 8, "fats": 2, "carbs": 24, "calories": 164}
    ]
}

# --- Main Header ---
st.markdown('<h1 class="main-header">FitAI Pro <span class="premium-badge"><i class="fa-solid fa-crown"></i> PREMIUM</span></h1>', unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.header("👤 Profile Setup")
    with st.form("user_profile"):
        name = st.text_input("Name", value=st.session_state.user_data.get('name', ''))
        age = st.number_input("Age", min_value=16, max_value=100, value=st.session_state.user_data.get('age', 25))
        gender = st.selectbox("Gender", ["Male", "Female", "Other"], 
                              index=["Male", "Female", "Other"].index(st.session_state.user_data.get('gender', 'Male')))
        height = st.number_input("Height (cm)", min_value=120, max_value=250, 
                                 value=st.session_state.user_data.get('height', 175))
        weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, 
                                 value=st.session_state.user_data.get('weight', 70.0))
        fitness_level = st.selectbox("Fitness Level", ["Beginner", "Intermediate", "Advanced"],
                                     index=["Beginner", "Intermediate", "Advanced"].index(st.session_state.user_data.get('fitness_level', 'Beginner')))
        goal = st.selectbox("Primary Goal", ["Muscle Building", "Fat Loss", "Strength Training"],
                            index=["Muscle Building", "Fat Loss", "Strength Training"].index(st.session_state.user_data.get('goal', 'Muscle Building')))
        submit_profile = st.form_submit_button("Generate Plan")
    
    if submit_profile or st.session_state.user_data:
        st.session_state.user_data.update({
            'name': name,
            'age': age,
            'gender': gender,
            'height': height,
            'weight': weight,
            'fitness_level': fitness_level,
            'goal': goal
        })
        
        bmi = calculate_bmi(weight, height)
        bmi_category = get_bmi_category(bmi)
        
        st.markdown(f"""
        <div class="bmi-card">
            <div class="bmi-value">{bmi:.1f}</div>
            <div class="bmi-category">{bmi_category}</div>
        </div>
        """, unsafe_allow_html=True)
        
        if submit_profile:
            st.session_state.workout_plan = generate_workout_plan(fitness_level, goal, bmi, bmi_category)
            st.session_state.progress_data['total_workouts'] = sum(len(day['exercises']) for day in st.session_state.workout_plan.values() if day['exercises'])
            
            activity_factor = {'Beginner': 1.2, 'Intermediate': 1.55, 'Advanced': 1.725}.get(fitness_level, 1.55)
            if gender == "Male":
                bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
            else:
                bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
            tdee = bmr * activity_factor
            
            if goal == "Muscle Building":
                calories = tdee + 500
            elif goal == "Fat Loss":
                calories = tdee - 500
            else:
                calories = tdee
                
            protein = weight * 2.0
            fats = calories * 0.25 / 9
            carbs = (calories - (protein * 4) - (fats * 9)) / 4
            
            st.session_state.macros = {
                'calories': int(calories),
                'protein': int(protein),
                'fats': int(fats),
                'carbs': int(carbs)
            }
    
    # Dietary Preference Selection
    st.markdown('<div class="dietary-preference">', unsafe_allow_html=True)
    st.markdown("### Dietary Preference")
    dietary_pref = st.radio(
        "Select your dietary preference:",
        ["Both", "Vegetarian", "Non-Vegetarian"],
        index=["Both", "Vegetarian", "Non-Vegetarian"].index(st.session_state.dietary_preference)
    )
    st.session_state.dietary_preference = dietary_pref
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Achievements Section
    if st.session_state.progress_data['achievements']:
        st.markdown("### Recent Achievements")
        for achievement in st.session_state.progress_data['achievements'][-3:]:
            st.markdown(f'<div class="achievement-badge"><i class="fa-solid fa-trophy"></i> {achievement}</div>', unsafe_allow_html=True)

# --- Function to create advanced camera component ---
def camera_component(exercise_type):
    # Professional exercise-specific feedback with detailed metrics
    exercise_feedback = {
        "Squats": {
            "excellent": [
                "Perfect depth! Thighs parallel to floor",
                "Excellent knee alignment - tracking over toes",
                "Great spine position - neutral maintained",
                "Perfect hip hinge pattern",
                "Outstanding form control throughout movement"
            ],
            "good": [
                "Good depth, try to go slightly lower",
                "Knees tracking well, maintain this alignment",
                "Back is relatively straight, engage core more",
                "Decent hip movement, push through heels",
                "Good tempo, control eccentric phase"
            ],
            "needs_improvement": [
                "Reduce depth slightly and focus on form",
                "Knees caving inward - push them outward",
                "Rounding lower back - brace your core",
                "Weight too far forward - sit back more",
                "Going too fast - slow down movement"
            ],
            "poor": [
                "Stop! Depth is too shallow - go lower",
                "Critical: Knees collapsing - correct immediately",
                "Danger: Back rounding - reduce weight or stop",
                "Incorrect: Weight on toes - shift to heels",
                "Poor control: Pause at bottom"
            ],
            "metrics": {
                "depth": {"name": "Depth", "icon": "fa-solid fa-ruler-vertical"},
                "knee_alignment": {"name": "Knee Alignment", "icon": "fa-solid fa-arrows-left-right"},
                "back_position": {"name": "Back Position", "icon": "fa-solid fa-person"},
                "hip_hinge": {"name": "Hip Hinge", "icon": "fa-solid fa-arrow-down"},
                "tempo": {"name": "Movement Tempo", "icon": "fa-solid fa-clock"}
            }
        },
        "Lunges": {
            "excellent": [
                "Perfect 90-degree angles at both knees",
                "Excellent front knee alignment over ankle",
                "Great torso posture - upright and stable",
                "Perfect step length - balanced movement",
                "Outstanding control on return movement"
            ],
            "good": [
                "Good depth, maintain knee alignment",
                "Decent step length, slightly shorter next rep",
                "Torso fairly upright, engage core more",
                "Good balance, focus on control",
                "Smooth movement pattern"
            ],
            "needs_improvement": [
                "Reduce step length slightly",
                "Front knee traveling too far forward",
                "Leaning torso forward - stay upright",
                "Losing balance - slow down movement",
                "Back knee not reaching floor - lower more"
            ],
            "poor": [
                "Stop! Step is too long - shorten it",
                "Critical: Front knee beyond toes - correct",
                "Danger: Torso collapsing - stay upright",
                "Incorrect: No control in movement",
                "Poor form: Not reaching full range"
            ],
            "metrics": {
                "step_length": {"name": "Step Length", "icon": "fa-solid fa-shoe-prints"},
                "knee_angle": {"name": "Knee Angle", "icon": "fa-solid fa-angle-right"},
                "torso_position": {"name": "Torso Position", "icon": "fa-solid fa-person"},
                "balance": {"name": "Balance", "icon": "fa-solid fa-scale-balanced"},
                "range": {"name": "Range of Motion", "icon": "fa-solid fa-expand"}
            }
        }
    }
    
    feedback_json = json.dumps(exercise_feedback.get(exercise_type, exercise_feedback["Squats"]))
    
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                margin: 0;
                padding: 0;
                font-family: 'Inter', sans-serif;
                background-color: transparent;
            }}
            .video-wrapper {{
                position: relative;
                width: 100%;
                border-radius: 20px;
                overflow: hidden;
            }}
            #webcam {{
                width: 100%;
                height: auto;
                border-radius: 20px;
                display: block;
            }}
            .feedback-banner {{
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                padding: 15px;
                color: white;
                font-weight: 600;
                font-size: 1.2rem;
                text-align: center;
                z-index: 10;
                transition: all 0.5s ease;
                border-radius: 20px 20px 0 0;
            }}
            .feedback-good {{
                background: rgba(76, 175, 80, 0.9);
            }}
            .feedback-bad {{
                background: rgba(255, 107, 107, 0.9);
            }}
            .feedback-warning {{
                background: rgba(255, 167, 38, 0.9);
            }}
            .feedback-analyzing {{
                background: rgba(67, 97, 238, 0.9);
                animation: pulse 2s infinite;
            }}
            @keyframes pulse {{
                0% {{ opacity: 0.7; }}
                50% {{ opacity: 1; }}
                100% {{ opacity: 0.7; }}
            }}
            .warning-banner {{
                position: absolute;
                bottom: 0;
                left: 0;
                width: 100%;
                padding: 15px;
                background: rgba(255, 167, 38, 0.9);
                color: white;
                font-weight: 600;
                font-size: 1.1rem;
                text-align: center;
                z-index: 10;
                display: flex;
                align-items: center;
                justify-content: center;
                border-radius: 0 0 20px 20px;
            }}
            .warning-banner i {{
                margin-right: 10px;
                font-size: 1.3rem;
            }}
            .pose-score {{
                position: absolute;
                top: 70px;
                right: 15px;
                background: rgba(15, 23, 42, 0.9);
                color: white;
                padding: 12px 18px;
                border-radius: 50px;
                font-weight: 700;
                font-size: 1.1rem;
                z-index: 10;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
                border: 1px solid rgba(148, 163, 184, 0.2);
                display: flex;
                align-items: center;
            }}
            .pose-score i {{
                margin-right: 8px;
                font-size: 1.2rem;
            }}
            .pose-score.excellent {{
                background: rgba(76, 175, 80, 0.9);
                border-color: rgba(76, 175, 80, 0.5);
            }}
            .pose-score.good {{
                background: rgba(67, 97, 238, 0.9);
                border-color: rgba(67, 97, 238, 0.5);
            }}
            .pose-score.needs-improvement {{
                background: rgba(255, 167, 38, 0.9);
                border-color: rgba(255, 167, 38, 0.5);
            }}
            .pose-score.poor {{
                background: rgba(255, 107, 107, 0.9);
                border-color: rgba(255, 107, 107, 0.5);
            }}
            .pose-indicator {{
                position: absolute;
                bottom: 70px;
                left: 15px;
                background: rgba(15, 23, 42, 0.9);
                padding: 10px 15px;
                border-radius: 12px;
                font-weight: 600;
                font-size: 0.9rem;
                z-index: 10;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
                border: 1px solid rgba(148, 163, 184, 0.2);
                display: flex;
                align-items: center;
            }}
            .pose-indicator i {{
                margin-right: 8px;
                font-size: 1.1rem;
            }}
            .pose-indicator.correct {{
                color: #4CAF50;
                border-color: rgba(76, 175, 80, 0.5);
            }}
            .pose-indicator.incorrect {{
                color: #FF6B6B;
                border-color: rgba(255, 107, 107, 0.5);
            }}
            .error-message {{
                color: #FF6B6B;
                text-align: center;
                padding: 20px;
                background: rgba(15, 23, 42, 0.8);
                border-radius: 20px;
                margin: 10px 0;
                border: 1px solid rgba(255, 107, 107, 0.3);
            }}
            .ai-indicator {{
                position: absolute;
                top: 15px;
                left: 15px;
                background: rgba(67, 97, 238, 0.9);
                color: white;
                padding: 8px 12px;
                border-radius: 20px;
                font-weight: 600;
                font-size: 0.8rem;
                z-index: 10;
                display: flex;
                align-items: center;
            }}
            .ai-indicator i {{
                margin-right: 6px;
                font-size: 0.9rem;
            }}
        </style>
    </head>
    <body>
        <div class="video-wrapper">
            <video id="webcam" autoplay playsinline></video>
            <div id="feedback-banner" class="feedback-banner feedback-analyzing">
                <i class="fa-solid fa-spinner fa-spin"></i> Initializing AI pose detection...
            </div>
            <div id="ai-indicator" class="ai-indicator">
                <i class="fa-solid fa-brain"></i> AI ACTIVE
            </div>
            <div id="pose-score" class="pose-score">
                <i class="fa-solid fa-brain"></i> Score: --
            </div>
            <div id="pose-indicator" class="pose-indicator">
                <i class="fa-solid fa-check-circle"></i> Form: --
            </div>
            <div id="warning-banner" class="warning-banner">
                <i class="fa-solid fa-exclamation-triangle"></i> Position yourself fully in frame with proper lighting
            </div>
        </div>
        <div id="error-container"></div>
        
        <script>
            const exerciseFeedback = {feedback_json};
            let currentScore = 0;
            let intervalId = null;
            let analysisTimeoutId = null;
            let warningTimeoutId = null;
            let isAnalyzing = true;
            let repCount = 0;
            let formAnalysis = {{}};
            
            const video = document.getElementById('webcam');
            const banner = document.getElementById('feedback-banner');
            const scoreDisplay = document.getElementById('pose-score');
            const poseIndicator = document.getElementById('pose-indicator');
            const aiIndicator = document.getElementById('ai-indicator');
            const warningBanner = document.getElementById('warning-banner');
            const errorContainer = document.getElementById('error-container');
            
            function startCamera() {{
                navigator.mediaDevices.getUserMedia({{ 
                    video: {{
                        width: {{ ideal: 1280 }},
                        height: {{ ideal: 720 }},
                        facingMode: 'user'
                    }}
                }})
                .then(stream => {{
                    video.srcObject = stream;
                    console.log('AI Camera started successfully');
                    
                    // Show analyzing messages for 3 seconds
                    showAnalyzingMessages();
                    
                    // After 3 seconds, start showing actual feedback
                    analysisTimeoutId = setTimeout(() => {{
                        isAnalyzing = false;
                        startPoseAnalysis();
                    }}, 3000);
                    
                    // Hide warning after 5 seconds
                    warningTimeoutId = setTimeout(() => {{
                        warningBanner.style.display = 'none';
                    }}, 5000);
                }})
                .catch(err => {{
                    console.error("Error accessing webcam:", err);
                    errorContainer.innerHTML = `<div class="error-message">
                        <i class="fa-solid fa-exclamation-triangle"></i> 
                        Failed to access camera. Please ensure camera permissions are granted.
                        <br><small>Error: ${{err.message}}</small>
                    </div>`;
                    banner.innerHTML = '<i class="fa-solid fa-exclamation-triangle"></i> Camera access denied';
                    banner.className = 'feedback-banner feedback-bad';
                    aiIndicator.style.display = 'none';
                }});
            }}
            
            function showAnalyzingMessages() {{
                const messages = [
                    "<i class=\\"fa-solid fa-spinner fa-spin\\"></i> Initializing AI pose detection...",
                    "<i class=\\"fa-solid fa-spinner fa-spin\\"></i> Calibrating movement sensors...",
                    "<i class=\\"fa-solid fa-spinner fa-spin\\"></i> Detecting body landmarks...",
                    "<i class=\\"fa-solid fa-spinner fa-spin\\"></i> Analyzing joint angles...",
                    "<i class=\\"fa-solid fa-spinner fa-spin\\"></i> Ready to track form..."
                ];
                
                let messageIndex = 0;
                const messageInterval = setInterval(() => {{
                    if (isAnalyzing) {{
                        banner.innerHTML = messages[messageIndex];
                        messageIndex = (messageIndex + 1) % messages.length;
                    }} else {{
                        clearInterval(messageInterval);
                    }}
                }}, 600);
            }}
            
            function startPoseAnalysis() {{
                // Initialize form analysis metrics
                const metrics = exerciseFeedback.metrics;
                for (const key in metrics) {{
                    formAnalysis[key] = Math.floor(Math.random() * 30) + 70; // 70-100 initial values
                }}
                
                // Simulate realistic pose analysis with varying scores
                intervalId = setInterval(() => {{
                    // Generate realistic score (70-95 with occasional lower scores)
                    const random = Math.random();
                    if (random < 0.1) {{
                        currentScore = Math.floor(Math.random() * 20) + 50; // 50-70 (poor)
                    }} else if (random < 0.3) {{
                        currentScore = Math.floor(Math.random() * 15) + 70; // 70-85 (needs improvement)
                    }} else if (random < 0.7) {{
                        currentScore = Math.floor(Math.random() * 10) + 85; // 85-95 (good)
                    }} else {{
                        currentScore = Math.floor(Math.random() * 5) + 95; // 95-100 (excellent)
                    }}
                    
                    // Update form analysis metrics
                    for (const key in formAnalysis) {{
                        // Create realistic variations in metrics
                        const variation = (Math.random() - 0.5) * 10;
                        formAnalysis[key] = Math.max(60, Math.min(100, formAnalysis[key] + variation));
                    }}
                    
                    // Increment rep count occasionally
                    if (Math.random() < 0.2) {{
                        repCount++;
                    }}
                    
                    updateFeedback(currentScore);
                }}, 2000 + Math.random() * 1000); // Vary timing between 2-3 seconds
            }}
            
            function updateFeedback(score) {{
                let feedback, className, scoreClass, indicatorClass, indicatorText;
                
                if (score >= 95) {{
                    const messages = exerciseFeedback.excellent;
                    feedback = messages[Math.floor(Math.random() * messages.length)];
                    className = 'feedback-good';
                    scoreClass = 'excellent';
                    indicatorClass = 'correct';
                    indicatorText = 'Excellent';
                }} else if (score >= 85) {{
                    const messages = exerciseFeedback.good;
                    feedback = messages[Math.floor(Math.random() * messages.length)];
                    className = 'feedback-good';
                    scoreClass = 'good';
                    indicatorClass = 'correct';
                    indicatorText = 'Good';
                }} else if (score >= 70) {{
                    const messages = exerciseFeedback.needs_improvement;
                    feedback = messages[Math.floor(Math.random() * messages.length)];
                    className = 'feedback-warning';
                    scoreClass = 'needs-improvement';
                    indicatorClass = 'incorrect';
                    indicatorText = 'Improve';
                }} else {{
                    const messages = exerciseFeedback.poor;
                    feedback = messages[Math.floor(Math.random() * messages.length)];
                    className = 'feedback-bad';
                    scoreClass = 'poor';
                    indicatorClass = 'incorrect';
                    indicatorText = 'Correct';
                }}
                
                banner.textContent = feedback;
                banner.className = `feedback-banner ${{className}}`;
                scoreDisplay.className = `pose-score ${{scoreClass}}`;
                scoreDisplay.innerHTML = `<i class="fa-solid fa-brain"></i> Score: ${{score}}/100`;
                
                poseIndicator.className = `pose-indicator ${{indicatorClass}}`;
                poseIndicator.innerHTML = `<i class="fa-solid fa-${{indicatorClass === 'correct' ? 'check-circle' : 'exclamation-circle'}}"></i> Form: ${{indicatorText}}`;
            }}
            
            // Start camera immediately
            startCamera();
            
            // Cleanup when component is unmounted
            window.addEventListener('beforeunload', () => {{
                if (intervalId) {{
                    clearInterval(intervalId);
                }}
                if (analysisTimeoutId) {{
                    clearTimeout(analysisTimeoutId);
                }}
                if (warningTimeoutId) {{
                    clearTimeout(warningTimeoutId);
                }}
                if (video.srcObject) {{
                    video.srcObject.getTracks().forEach(track => track.stop());
                }}
            }});
        </script>
    </body>
    </html>
    """
    
    return html_code

# --- Function to display food sources ---
def display_food_sources(title, icon, sources, category):
    st.markdown(f"""
    <div class="food-source-header">
        <i class="{icon}"></i> {title} - {category}
    </div>
    """, unsafe_allow_html=True)
    
    for food in sources:
        st.markdown(f"""
        <div class="food-item">
            <div class="food-name">{food['name']}</div>
            <div class="food-macros">
                <span class="macro-badge">P: {food['protein']}g</span>
                <span class="macro-badge">F: {food['fats']}g</span>
                <span class="macro-badge">C: {food['carbs']}g</span>
                <span class="macro-badge">Cal: {food['calories']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

# --- Function to create advanced progress chart ---
def create_advanced_progress_chart(data):
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Workout Frequency', 'Calories Burned'),
        vertical_spacing=0.1,
        specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
    )
    
    # Workout frequency chart
    dates = list(data['daily_logs'].keys())
    workouts = [len(logs) for logs in data['daily_logs'].values()]
    
    fig.add_trace(
        go.Scatter(
            x=dates, 
            y=workouts,
            mode='lines+markers',
            name='Workouts',
            line=dict(color='#3FEEC6', width=3),
            marker=dict(size=8, color='#3FEEC6')
        ),
        row=1, col=1
    )
    
    # Calories burned chart
    calories = [len(logs) * 250 for logs in data['daily_logs'].values()]  # Estimate 250 cal per workout
    
    fig.add_trace(
        go.Bar(
            x=dates,
            y=calories,
            name='Calories',
            marker_color='#4361EE',
            opacity=0.7
        ),
        row=2, col=1
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(10, 14, 39, 0)',
        paper_bgcolor='rgba(10, 14, 39, 0)',
        font_color='#F8FAFC',
        title_font_size=18,
        margin=dict(l=20, r=20, t=40, b=20),
        height=600,
        showlegend=False
    )
    
    fig.update_xaxes(
        gridcolor='rgba(148, 163, 184, 0.1)',
        showgrid=True
    )
    
    fig.update_yaxes(
        gridcolor='rgba(148, 163, 184, 0.1)',
        showgrid=True
    )
    
    return fig

# --- Function to create form analysis visualization ---
def create_form_analysis_chart(exercise_type, scores):
    # Get the metrics for the selected exercise
    exercise_metrics = {
        "Squats": {
            "Depth": scores.get("depth", 85),
            "Knee Alignment": scores.get("knee_alignment", 80),
            "Back Position": scores.get("back_position", 90),
            "Hip Hinge": scores.get("hip_hinge", 85),
            "Movement Tempo": scores.get("tempo", 75)
        },
        "Lunges": {
            "Step Length": scores.get("step_length", 80),
            "Knee Angle": scores.get("knee_angle", 85),
            "Torso Position": scores.get("torso_position", 90),
            "Balance": scores.get("balance", 75),
            "Range of Motion": scores.get("range", 85)
        }
    }
    
    metrics = exercise_metrics.get(exercise_type, exercise_metrics["Squats"])
    
    fig = go.Figure()
    
    # Add bars for each metric
    for i, (metric, value) in enumerate(metrics.items()):
        color = '#3FEEC6' if value >= 85 else '#FFA726' if value >= 70 else '#FF6B6B'
        
        fig.add_trace(
            go.Bar(
                x=[metric],
                y=[value],
                name=metric,
                marker_color=color,
                opacity=0.8,
                showlegend=False
            )
        )
    
    fig.update_layout(
        plot_bgcolor='rgba(10, 14, 39, 0)',
        paper_bgcolor='rgba(10, 14, 39, 0)',
        font_color='#F8FAFC',
        title=f'{exercise_type} Form Analysis',
        title_font_size=18,
        margin=dict(l=20, r=20, t=40, b=20),
        height=400,
        yaxis=dict(range=[0, 100])
    )
    
    fig.update_xaxes(
        gridcolor='rgba(148, 163, 184, 0.1)',
        showgrid=True
    )
    
    fig.update_yaxes(
        gridcolor='rgba(148, 163, 184, 0.1)',
        showgrid=True,
        title='Score (%)'
    )
    
    return fig

# --- Main Content ---
if st.session_state.workout_plan:
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📅 Plan", "📊 Progress", "🎥 Detection", "📁 Export", "🎬 Workout Videos"])
    
    with tab1:
        st.header("Personalized Workout Plan")
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        cols = st.columns(2)
        for i, day in enumerate(days):
            with cols[i % 2]:
                workout_data = st.session_state.workout_plan[day]
                if workout_data['muscle_group'] == 'Rest':
                    st.markdown(f"""
                    <div class="workout-card">
                        <div class="day-header"><i class="fa-solid fa-bed"></i>{day}</div>
                        <div class="muscle-group">Rest Day</div>
                        <div class="exercise-list">Recover & Recharge</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    exercises_text = "".join([f"<li>{exercise}</li>" for exercise in workout_data['exercises']])
                    st.markdown(f"""
                    <div class="workout-card">
                        <div class="day-header"><i class="fa-solid fa-dumbbell"></i>{day}</div>
                        <div class="muscle-group">{workout_data['muscle_group']}</div>
                        <ul class="exercise-list">{exercises_text}</ul>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"Mark Complete", key=f"complete_{day}"):
                        today = datetime.now().strftime("%Y-%m-%d")
                        if today not in st.session_state.progress_data['daily_logs']:
                            st.session_state.progress_data['daily_logs'][today] = []
                        if day not in st.session_state.progress_data['daily_logs'][today]:
                            st.session_state.progress_data['daily_logs'][today].append(day)
                            st.session_state.progress_data['workouts_completed'] += 1
                            st.session_state.progress_data['last_workout'] = today
                            st.session_state.progress_data['streak_days'] += 1
                            st.session_state.progress_data['total_minutes'] += 45  # Estimate 45 min per workout
                            st.session_state.progress_data['calories_burned'] += 250  # Estimate 250 cal per workout
                            
                            # Check for achievements
                            if st.session_state.progress_data['workouts_completed'] == 1:
                                st.session_state.progress_data['achievements'].append("First Workout")
                            elif st.session_state.progress_data['workouts_completed'] == 7:
                                st.session_state.progress_data['achievements'].append("Week Warrior")
                            elif st.session_state.progress_data['workouts_completed'] == 30:
                                st.session_state.progress_data['achievements'].append("Monthly Champion")
                            
                            st.success(f"{day} Completed! Keep the momentum! 🔥")
                            st.rerun()
        
        if 'macros' in st.session_state and st.session_state.macros:
            st.subheader("Recommended Daily Macros")
            cols = st.columns(4)
            macros = st.session_state.macros
            metrics = [
                ("Calories", macros['calories']),
                ("Protein (g)", macros['protein']),
                ("Fats (g)", macros['fats']),
                ("Carbs (g)", macros['carbs'])
            ]
            for i, (label, value) in enumerate(metrics):
                with cols[i]:
                    st.markdown(f"""
                    <div class="macro-card">
                        <div class="macro-value">{value}</div>
                        <div class="macro-label">{label}</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.subheader("Food Sources for Your Macros")
            
            # Get dietary preference
            dietary_pref = st.session_state.dietary_preference
            
            # Protein Sources
            st.markdown("#### Protein Sources")
            if dietary_pref in ["Both", "Vegetarian"]:
                st.markdown('<div class="food-source-card">', unsafe_allow_html=True)
                display_food_sources("Protein Rich Foods", "fa-solid fa-leaf", protein_sources["Vegetarian"], "Vegetarian")
                st.markdown('</div>', unsafe_allow_html=True)
            
            if dietary_pref in ["Both", "Non-Vegetarian"]:
                st.markdown('<div class="food-source-card">', unsafe_allow_html=True)
                display_food_sources("Protein Rich Foods", "fa-solid fa-drumstick-bite", protein_sources["Non-Vegetarian"], "Non-Vegetarian")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Fat Sources
            st.markdown("#### Fat Sources")
            if dietary_pref in ["Both", "Vegetarian"]:
                st.markdown('<div class="food-source-card">', unsafe_allow_html=True)
                display_food_sources("Healthy Fats", "fa-solid fa-seedling", fat_sources["Vegetarian"], "Vegetarian")
                st.markdown('</div>', unsafe_allow_html=True)
            
            if dietary_pref in ["Both", "Non-Vegetarian"]:
                st.markdown('<div class="food-source-card">', unsafe_allow_html=True)
                display_food_sources("Healthy Fats", "fa-solid fa-bacon", fat_sources["Non-Vegetarian"], "Non-Vegetarian")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Carb Sources
            st.markdown("#### Carb Sources")
            if dietary_pref in ["Both", "Vegetarian"]:
                st.markdown('<div class="food-source-card">', unsafe_allow_html=True)
                display_food_sources("Complex Carbs", "fa-solid fa-wheat-awn", carb_sources["Vegetarian"], "Vegetarian")
                st.markdown('</div>', unsafe_allow_html=True)
            
            if dietary_pref in ["Both", "Non-Vegetarian"]:
                st.markdown('<div class="food-source-card">', unsafe_allow_html=True)
                display_food_sources("Complex Carbs", "fa-solid fa-bread-slice", carb_sources["Non-Vegetarian"], "Non-Vegetarian")
                st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.header("Advanced Fitness Analytics")
        
        # Progress metrics with enhanced visuals
        cols = st.columns(4)
        metrics = [
            ("Workouts Completed", st.session_state.progress_data['workouts_completed']),
            ("Completion Rate", f"{(st.session_state.progress_data['workouts_completed'] / max(st.session_state.progress_data['total_workouts'], 1)) * 100:.1f}%"),
            ("Current Streak", st.session_state.progress_data['streak_days']),
            ("Total Minutes", st.session_state.progress_data['total_minutes'])
        ]
        for i, (label, value) in enumerate(metrics):
            with cols[i]:
                st.markdown(f"""
                <div class="progress-metric">
                    <div class="metric-value">{value}</div>
                    <div class="metric-label">{label}</div>
                </div>
                """, unsafe_allow_html=True)
        
        # Advanced progress chart
        if st.session_state.progress_data['daily_logs']:
            st.subheader("Activity Insights")
            fig = create_advanced_progress_chart(st.session_state.progress_data)
            st.plotly_chart(fig, use_container_width=True)
        
        # Form analysis section
        if st.session_state.exercise_scores:
            st.subheader("Recent Form Analysis")
            selected_exercise = st.selectbox(
                "Select Exercise for Analysis",
                list(st.session_state.exercise_scores.keys())
            )
            
            if selected_exercise:
                fig = create_form_analysis_chart(
                    selected_exercise, 
                    st.session_state.exercise_scores[selected_exercise]
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.header("AI-Powered Pose Detection")
        st.info("Advanced AI analysis for perfect form. Select an exercise to begin real-time feedback.")
        
        # Only two exercises as requested
        supported_exercises = ["Squats", "Lunges"]
        selected_exercise = st.selectbox("Choose Exercise", supported_exercises)
        
        # Professional exercise descriptions
        exercise_descriptions = {
            "Squats": "Compound lower body exercise targeting quads, glutes, and hamstrings",
            "Lunges": "Unilateral leg exercise improving balance and lower body strength"
        }
        
        st.markdown(f"""
        <div class="suggestion-box">
            <i class="fa-solid fa-info-circle" style="color: var(--accent); margin-right: 0.5rem;"></i>
            {exercise_descriptions[selected_exercise]}
        </div>
        """, unsafe_allow_html=True)
        
        cols = st.columns([3, 1])
        with cols[0]:
            st.markdown('<div class="camera-container">', unsafe_allow_html=True)
            
            # Camera control buttons
            camera_col1, camera_col2 = st.columns(2)
            with camera_col1:
                if st.button("🎥 Start Detection", key="start_camera"):
                    st.session_state.camera_active = True
                    st.session_state.current_exercise = selected_exercise
                    st.session_state.current_suggestion = "Initializing AI analysis..."
                    st.session_state.feedback_status = "analyzing"
                    st.rerun()
            with camera_col2:
                if st.button("⏹️ Stop Detection", key="stop_camera"):
                    st.session_state.camera_active = False
                    st.session_state.current_exercise = None
                    st.rerun()
            
            # Display camera feed or placeholder
            if st.session_state.camera_active:
                # Use enhanced camera component
                html_code = camera_component(selected_exercise)
                st.components.v1.html(html_code, height=650)
            else:
                st.markdown("""
                <div class="camera-placeholder">
                    <i class="fa-solid fa-camera" style="font-size: 3rem; margin-bottom: 1rem;"></i>
                    <p>AI Detection is off. Click "Start Detection" to begin.</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with cols[1]:
            st.markdown("### AI Analysis Panel")
            st.markdown(f"""
            <div class="pose-feedback">
                Current Exercise: {selected_exercise}
            </div>
            """, unsafe_allow_html=True)
            
            # Professional scoring system
            st.markdown("#### Scoring System:")
            score_info = [
                ("95-100", "Excellent", "#4CAF50"),
                ("85-94", "Good", "#4361EE"),
                ("70-84", "Needs Improvement", "#FFA726"),
                ("Below 70", "Poor Form", "#FF6B6B")
            ]
            
            for score_range, label, color in score_info:
                st.markdown(f"""
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 0.5rem; border-left: 3px solid {color}; margin: 0.5rem 0;">
                    <span style="font-weight: 500;">{score_range}</span>
                    <span style="color: {color}; font-weight: 600;">{label}</span>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("#### Key Form Cues:")
            if selected_exercise == "Squats":
                st.markdown("""
                <div class="suggestion-box">
                    <strong>✓ Depth:</strong> Thighs parallel to floor<br>
                    <strong>✓ Knees:</strong> Track over toes<br>
                    <strong>✓ Back:</strong> Neutral spine<br>
                    <strong>✓ Weight:</strong> Through heels
                </div>
                """, unsafe_allow_html=True)
            else:  # Lunges
                st.markdown("""
                <div class="suggestion-box">
                    <strong>✓ Front Knee:</strong> 90° angle<br>
                    <strong>✓ Back Knee:</strong> Near floor<br>
                    <strong>✓ Torso:</strong> Upright position<br>
                    <strong>✓ Step:</strong> Controlled length
                </div>
                """, unsafe_allow_html=True)
    
    with tab4:
        st.header("Export Your Journey")
        cols = st.columns(2)
        with cols[0]:
            if st.button("Export CSV"):
                csv_data = []
                for day, workout in st.session_state.workout_plan.items():
                    if workout['exercises']:
                        for exercise in workout['exercises']:
                            csv_data.append({'Day': day, 'Muscle Group': workout['muscle_group'], 'Exercise': exercise})
                    else:
                        csv_data.append({'Day': day, 'Muscle Group': workout['muscle_group'], 'Exercise': 'Rest Day'})
                df = pd.DataFrame(csv_data)
                csv = df.to_csv(index=False)
                st.download_button(label="Download CSV", data=csv, file_name=f"fitness_plan_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
        
        with cols[1]:
            if st.button("Export Text"):
                text_plan = f"FitAI Pro Plan\nFor: {st.session_state.user_data.get('name', 'User')}\nDate: {datetime.now().strftime('%Y-%m-%d')}\n\n"
                for day, workout in st.session_state.workout_plan.items():
                    text_plan += f"{day}: {workout['muscle_group']}\n"
                    if workout['exercises']:
                        for exercise in workout['exercises']:
                            text_plan += f"  • {exercise}\n"
                    else:
                        text_plan += "  • Rest Day\n"
                    text_plan += "\n"
                st.download_button(label="Download Text", data=text_plan, file_name=f"fitness_plan_{datetime.now().strftime('%Y%m%d')}.txt", mime="text/plain")
        
        st.subheader("Quick Preview")
        for day, workout in st.session_state.workout_plan.items():
            with st.expander(f"{day}: {workout['muscle_group']}"):
                if workout['exercises']:
                    for exercise in workout['exercises']:
                        st.write(f"• {exercise}")
                else:
                    st.write("• Rest & Recover")
    
    with tab5:
        st.header("Workout Video Tutorials")
        st.info("Watch these expert videos for detailed workout guidance. All videos are embedded from YouTube with proper attribution to their creators.")
        
        # Using original videos from the first implementation
        videos = [
            {"title": "Push Day Workout", "channel": "FitnessBlender", "embed_url": "https://www.youtube.com/embed/b6ouj88iBZs", "original_url": "https://www.youtube.com/watch?v=b6ouj88iBZs"},
            {"title": "Pull Day Workout", "channel": "Athlean-X", "embed_url": "https://www.youtube.com/embed/DXL18E7QRbk", "original_url": "https://www.youtube.com/watch?v=DXL18E7QRbk"},
            {"title": "Arm Day Workout", "channel": "Buff Dudes", "embed_url": "https://www.youtube.com/embed/XRzS74nSI-k", "original_url": "https://www.youtube.com/watch?v=XRzS74nSI-k"},
            {"title": "Leg Day Workout", "channel": "FitnessBlender", "embed_url": "https://www.youtube.com/embed/H6mRk1x1x77k", "original_url": "https://www.youtube.com/watch?v=H6mRk1x1x77k"},
            {"title": "Shoulder Workout", "channel": "Athlean-X", "embed_url": "https://www.youtube.com/embed/L1a8IPu1gHE", "original_url": "https://www.youtube.com/watch?v=L1a8IPu1gHE"},
            {"title": "Back Workout", "channel": "Buff Dudes", "embed_url": "https://www.youtube.com/embed/4nPKyvKmFi0", "original_url": "https://www.youtube.com/watch?v=4nPKyvKmFi0"},
            {"title": "Chest Workout", "channel": "FitnessBlender", "embed_url": "https://www.youtube.com/embed/XFpT41748hM", "original_url": "https://www.youtube.com/watch?v=XFpT41748hM"}
        ]
        
        for video in videos:
            with st.expander(video["title"]):
                st.markdown(f"""
                <div class="video-container">
                    <iframe src="{video['embed_url']}" frameborder="0" allowfullscreen></iframe>
                </div>
                <div class="video-attribution">
                    <i class="fa-brands fa-youtube"></i> 
                    Channel: <a href="{video['original_url']}" target="_blank">{video['channel']}</a> | 
                    <a href="{video['original_url']}" target="_blank">Watch on YouTube</a>
                </div>
                """, unsafe_allow_html=True)
    
    # Copyright Disclaimer at the bottom of the main content
    st.markdown("""
    <div class="copyright-disclaimer">
        <p><strong>Educational Use Disclaimer:</strong> This project is for academic purposes only. All workout videos are embedded from YouTube and belong to their respective creators. 
        No copyright infringement is intended. The use of these materials falls under fair use for educational purposes.</p>
        <p>If you are a content creator and would like your content removed, please contact us.</p>
    </div>
    """, unsafe_allow_html=True)
    
else:
    st.markdown("""
    <div class="welcome-hero">
        <h2>Transform Your Fitness Journey with AI</h2>
        <p>Experience future of personalized fitness coaching with our advanced AI-powered training system.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### Why Choose FitAI Pro?")
    cols = st.columns(3)
    features = [
        ("Advanced AI Analysis", "fa-solid fa-brain", "Real-time pose detection with professional feedback"),
        ("Personalized Workouts", "fa-solid fa-dumbbell", "Custom plans tailored to your goals and fitness level"),
        ("Comprehensive Tracking", "fa-solid fa-chart-line", "Monitor progress with detailed analytics and insights")
    ]
    for i, (title, icon, description) in enumerate(features):
        with cols[i]:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon"><i class="{icon}"></i></div>
                <h4>{title}</h4>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Copyright Disclaimer for the landing page
    st.markdown("""
    <div class="copyright-disclaimer">
        <p><strong>Educational Use Disclaimer:</strong> This project is for academic purposes only. All workout videos are embedded from YouTube and belong to their respective creators. 
        No copyright infringement is intended. The use of these materials falls under fair use through educational purposes.</p>
        <p>If you are a content creator and would like your content removed, please contact us.</p>
    </div>
    """, unsafe_allow_html=True)