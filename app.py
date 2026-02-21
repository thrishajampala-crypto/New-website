import streamlit as st
import pandas as pd
import os
from datetime import datetime
from dotenv import load_dotenv
from fpdf import FPDF
from backend_logic import CurriculumBackend

# --- 1. CONFIGURATION & STYLING ---
load_dotenv()
st.set_page_config(page_title="GenAI Curriculum Designer", layout="centered")

# Initialize the backend controller
if 'backend' not in st.session_state:
    st.session_state.backend = CurriculumBackend()

# Professional CSS for the purple glassmorphism theme
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .main-card {
        background-color: rgba(255, 255, 255, 0.95);
        padding: 30px;
        border-radius: 20px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        color: #333;
        margin: auto;
    }
    div.stButton > button {
        width: 100%;
        background: linear-gradient(to right, #6a11cb 0%, #2575fc 100%) !important;
        color: white !important;
        border: none;
        padding: 10px;
        border-radius: 10px;
        font-weight: bold;
    }
    h1, h2, h3, label { color: #1a1a1a !important; }
    </style>
""", unsafe_allow_html=True)

# --- 2. SIDEBAR FOR API KEY (EMERGENCY BACKUP) ---
with st.sidebar:
    st.title("Settings")
    env_key = os.getenv("GOOGLE_API_KEY")
    if not env_key:
        st.warning("No API Key found in .env file.")
        manual_key = st.text_input("Enter Google API Key manually:", type="password")
        if manual_key:
            os.environ["GOOGLE_API_KEY"] = manual_key
            st.session_state.backend = CurriculumBackend() # Re-init with new key
            st.success("API Key loaded!")
    else:
        st.success("API Key loaded from .env")

# --- 3. UTILITY FUNCTIONS ---
def generate_pdf_bytes(skill, df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(200, 10, text=f"Curriculum: {skill}", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("helvetica", 'B', 10)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(30, 10, "Semester", 1, 0, 'C', True)
    pdf.cell(70, 10, "Module Name", 1, 0, 'C', True)
    pdf.cell(90, 10, "Outcomes", 1, 1, 'C', True)
    pdf.set_font("helvetica", '', 9)
    for _, row in df.iterrows():
        pdf.cell(30, 10, str(row.get('Semester', '')), 1, 0, 'C')
        pdf.cell(70, 10, str(row.get('Module Name', '')), 1)
        pdf.cell(90, 10, str(row.get('Key Outcomes', '')), 1, 1)
    return pdf.output()

# --- 4. SESSION STATE ---
for key in ['logged_in', 'page', 'user_email']:
    if key not in st.session_state:
        if key == 'logged_in': st.session_state[key] = False
        elif key == 'page': st.session_state[key] = "login"
        else: st.session_state[key] = ""

# --- 5. PAGE VIEWS ---

def login_page():
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.title("Applier Login")
    email = st.text_input("Email", placeholder="abc@gmail.com")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if email and password:
            st.session_state.logged_in = True
            st.session_state.user_email = email
            st.session_state.page = "dashboard"
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

def dashboard_page():
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.title("Dashboard")
    st.write(f"Logged in as: **{st.session_state.user_email}**")
    col1, col2 = st.columns([3, 1])
    with col1: st.subheader("Your History")
    with col2:
        if st.button("+ New"):
            st.session_state.page = "generator"
            st.rerun()
    history = st.session_state.backend.get_user_history(st.session_state.user_email)
    if not history:
        st.info("No saved designs yet.")
    else:
        for idx, project in enumerate(history):
            if st.button(f"View {project['skill']}", key=f"h_{idx}"):
                st.session_state.current_df = pd.DataFrame(project['content'])
                st.session_state.current_skill = project['skill']
                st.session_state.page = "results"
                st.rerun()
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

def generator_page():
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.title("GenAI Curriculum Generator")
    skill = st.text_input("Skill", placeholder="e.g. Machine Learning")
    level = st.selectbox("Education Level", ["Diploma", "Degree", "Certification"])
    semesters = st.number_input("Number of Semesters", min_value=1, max_value=8, value=2)
    industry = st.text_input("Industry Focus", placeholder="e.g. AI Industry")
    
    if st.button("Generate Curriculum"):
        if not os.getenv("GOOGLE_API_KEY"):
            st.error("Missing API Key! Please enter it in the sidebar or add it to a .env file.")
            return
            
        if skill and industry:
            with st.spinner("AI is thinking..."):
                df = st.session_state.backend.generate_curriculum(skill, level, semesters, industry)
                if not df.empty:
                    st.session_state.backend.save_project(st.session_state.user_email, {'skill': skill, 'df': df})
                    st.session_state.current_df = df
                    st.session_state.current_skill = skill
                    st.session_state.page = "results"
                    st.rerun()
                else:
                    st.error("AI failed to generate. Check your API key or internet connection.")
    
    if st.button("← Back"):
        st.session_state.page = "dashboard"; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

def results_page():
    st.markdown('<div class="main-card">', unsafe_allow_html=True)
    st.title(f"Curriculum: {st.session_state.current_skill}")
    st.table(st.session_state.current_df)
    try:
        pdf_bytes = generate_pdf_bytes(st.session_state.current_skill, st.session_state.current_df)
        st.download_button("📥 Download PDF", data=pdf_bytes, file_name="Curriculum.pdf", mime="application/pdf")
    except Exception as e:
        st.error(f"Could not generate PDF: {e}")
        
    if st.button("Back to Dashboard"):
        st.session_state.page = "dashboard"; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

if not st.session_state.logged_in: login_page()
elif st.session_state.page == "dashboard": dashboard_page()
elif st.session_state.page == "generator": generator_page()
elif st.session_state.page == "results": results_page()