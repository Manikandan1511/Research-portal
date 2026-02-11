import streamlit as st
import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables for local development
load_dotenv()

# --- 1. SETUP GOOGLE AI CLIENT ---
def get_client():
    # Priority: Streamlit Secrets (Cloud) > .env file (Local)
    api_key = os.getenv("GOOGLE_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    return genai.Client(api_key=api_key)

# --- 2. MODAL POPUP (SCREENER STYLE) ---
@st.dialog("Concall Summary")
def show_summary_popup(summary_text, doc_name):
    """Creates the centered modal popup for the AI summary."""
    st.write(f"### {doc_name}")
    st.divider()
    # Gemini returns clean Markdown which Streamlit renders perfectly
    st.markdown(summary_text)

# --- 3. UI SETUP ---
st.set_page_config(page_title="Financial Research Portal", layout="wide")

# Custom CSS for Rounded Purple Action Buttons matching Screener.in style
st.markdown("""
    <style>
    div.stButton > button {
        border-radius: 20px;
        border: 1px solid #d1d1d1;
        background-color: white;
        color: #5e17eb;
        font-weight: bold;
        padding: 0.2rem 1rem;
        width: 100%;
    }
    div.stButton > button:hover {
        background-color: #5e17eb;
        color: white;
        border: 1px solid #5e17eb;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Financial Research Portal")
st.subheader("Next-Gen Transcript Analyzer")

client = get_client()

# Multiple file upload support
uploaded_files = st.file_uploader("Upload Transcripts (PDF)", type="pdf", accept_multiple_files=True)

if uploaded_files:
    st.write(f"### Documents ({len(uploaded_files)})")
    
    # Table Header to match Screener.in 
    h_col1, h_col2, h_col3 = st.columns([3, 1, 1])
    h_col1.write("**Filename**")
    h_col2.write("**Type**")
    h_col3.write("**Action**")
    st.divider()

    for uploaded_file in uploaded_files:
        d_col1, d_col2, d_col3 = st.columns([3, 1, 1])
        d_col1.write(uploaded_file.name)
        d_col2.write("Transcript")
        
        # Unique button for each file
        if d_col3.button("✨ AI Summary", key=f"btn_{uploaded_file.name}"):
            with st.spinner(f"Gemini is analyzing {uploaded_file.name}..."):
                # --- RETRY LOGIC FOR QUOTA (429 ERROR) ---
                max_retries = 3
                retry_delay = 50 # Suggested by your 42s error message
                model_id = "gemini-2.0-flash" # The latest stable model
                
                for attempt in range(max_retries):
                    try:
                        # 1. Cloud Upload for Vision Processing
                        file_upload = client.files.upload(
                            file=uploaded_file, 
                            config=types.UploadFileConfig(mime_type="application/pdf")
                        )
                        
                        # 2. Wait for processing state
                        while file_upload.state == "PROCESSING":
                            time.sleep(2)
                            file_upload = client.files.get(name=file_upload.name)

                        # 3. Content Generation
                        prompt = """
                        Analyze this earnings concall transcript and provide:
                        - **Management Tone**: (e.g., Optimistic, Defensive, Reassuring)
                        - **Key Positives**: (3-5 bullets)
                        - **Key Concerns**: (3-5 bullets)
                        - **Forward Guidance**: Specific revenue, margin, or capex numbers.
                        - **Growth Initiatives**: New plans mentioned.
                        Format in professional Markdown with bold headers.
                        """
                        
                        response = client.models.generate_content(
                            model=model_id,
                            contents=[file_upload, prompt]
                        )
                        
                        # 4. Display results in Popup
                        show_summary_popup(response.text, uploaded_file.name)
                        
                        # 5. Cleanup cloud storage
                        client.files.delete(name=file_upload.name)
                        break  # SUCCESS! Exit the retry loop
                        
                    except Exception as e:
                        if "429" in str(e):
                            if attempt < max_retries - 1:
                                st.warning(f"Quota reached. Retrying in {retry_delay}s... (Attempt {attempt+1}/{max_retries})")
                                time.sleep(retry_delay)
                            else:
                                st.error("Rate limit exceeded multiple times. Please wait a minute before trying again.")
                        else:
                            st.error(f"Analysis Error: {str(e)}")
                            break