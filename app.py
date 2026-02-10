import streamlit as st
import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# --- 1. SETUP GOOGLE AI ---
def get_client():
    api_key = os.getenv("GOOGLE_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
    return genai.Client(api_key=api_key)

# --- 2. MODAL POPUP ---
@st.dialog("Concall Summary")
def show_summary_popup(summary_text, doc_name):
    st.write(f"### {doc_name}")
    st.divider()
    st.markdown(summary_text)

# --- 3. UI SETUP ---
st.set_page_config(page_title="Financial Research Portal", layout="wide")

st.markdown("""
    <style>
    div.stButton > button {
        border-radius: 20px; border: 1px solid #d1d1d1;
        background-color: white; color: #5e17eb; font-weight: bold; width: 100%;
    }
    div.stButton > button:hover { background-color: #5e17eb; color: white; }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Financial Research Portal")
st.subheader("Next-Gen Transcript Analyzer")

client = get_client()

uploaded_files = st.file_uploader("Upload Transcripts (PDF)", type="pdf", accept_multiple_files=True)

if uploaded_files:
    st.write(f"### Documents ({len(uploaded_files)})")
    h1, h2, h3 = st.columns([3, 1, 1])
    h1.write("**Filename**"); h2.write("**Type**"); h3.write("**Action**")
    st.divider()

    for uploaded_file in uploaded_files:
        c1, c2, c3 = st.columns([3, 1, 1])
        c1.write(uploaded_file.name); c2.write("Transcript")
        
        if c3.button("✨ AI Summary", key=f"btn_{uploaded_file.name}"):
            with st.spinner(f"Gemini Cloud is reading {uploaded_file.name}..."):
                try:
                    # FIX: Explicitly set the mime_type to application/pdf
                    file_upload = client.files.upload(
                        file=uploaded_file, 
                        config=types.UploadFileConfig(mime_type="application/pdf")
                    )
                    
                    # Wait for processing state
                    while file_upload.state == "PROCESSING":
                        time.sleep(2)
                        file_upload = client.files.get(name=file_upload.name)

                    prompt = """
                    Analyze this earnings concall transcript and provide:
                    - **Management Tone**: (Optimistic/Cautious)
                    - **Key Positives**: (3-5 bullets)
                    - **Key Concerns**: (3-5 bullets)
                    - **Forward Guidance**: Specific revenue or capex numbers
                    - **Growth Initiatives**: New plans mentioned
                    Format in professional Markdown with bold headers.
                    """
                    
                    # Generate content using the file reference and latest model
                    response = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=[file_upload, prompt]
                    )
                    
                    show_summary_popup(response.text, uploaded_file.name)
                    
                    # Cleanup cloud file
                    client.files.delete(name=file_upload.name)
                    
                except Exception as e:
                    st.error(f"Cloud Analysis Error: {str(e)}")