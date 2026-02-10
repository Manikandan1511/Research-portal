# 📊 Financial Research Portal: Next-Gen Transcript Analyzer

A high-performance equity research tool built with **Streamlit** and **Google Gemini 2.0**. This application bypasses traditional PDF extraction limitations by utilizing **Multimodal Cloud Vision** to analyze complex financial transcripts (Earnings Calls, Business Updates) directly.

## 🚀 Features
* **Screener.in Inspired UI**: Professional dashboard layout with document tracking.
* **Native PDF Processing**: Uses `google-genai` to "read" documents in the cloud, eliminating "Text Extraction Failed" errors.
* **Interactive Summaries**: Click-to-view AI summaries in a clean modal popup.
* **Multi-File Support**: Upload and analyze multiple transcripts simultaneously.

## 🛠️ Tech Stack
* **Frontend**: Streamlit
* **AI Engine**: Google Gemini 2.0 Flash (Multimodal)
* **SDK**: `google-genai`
* **Environment**: Python 3.13

## 📦 Installation & Setup

1. **Clone the repository**:
   bash
   ```
   git clone [https://github.com/Manikandan1511/research-portal.git](https://github.com/Manikandan1511/research-portal.git)
   cd research-portal
   ```
2. **Install dependencies**:

Bash
pip install google-genai streamlit python-dotenv
Configure API Key: Create a .env file in the root directory:

Plaintext
GOOGLE_API_KEY=your_gemini_api_key_here
Run the app:
Bash
```
streamlit run app.py
```
## 🧠 Technical "Judgment Calls"

* **Pivoting to Cloud Vision**: Traditional libraries like pdfplumber failed on complex financial layouts. The tool now sends raw bytes to Gemini, utilizing native OCR for 100% accuracy.

* **Quota Management**: To handle 429 RESOURCE_EXHAUSTED errors on the Gemini Free Tier, the app includes a back-off strategy (waiting between requests) to stay within rate limits.

* **Tone & Guidance Extraction**: The system prompt is engineered to distinguish between factual "Forward Guidance" and subjective "Management Tone" (e.g., Defensive vs. Optimistic).

## 📊 Sample Analysis
* **The tool was tested using transcripts from**:

* **Kaynes Technology**: Addressing reporting errors and OSAT initiatives.

* **Marico**: Q3 FY26 earnings and the 4700BC acquisition.

* **Titagarh Rail Systems**: Ramping up Vande Bharat and Metro coach production.

## Developed by: Manikandan | CSE 2027
