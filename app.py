import streamlit as st
import requests

# The URL of our local FastAPI backend
API_URL = "http://127.0.0.1:8000/evaluate"

# Set up the page layout
st.set_page_config(page_title=" AI Screener", page_icon="📄", layout="wide")

st.title("📄AI Resume Screener")
st.markdown("Upload a candidate's resume and provide a job description to get an AI-powered evaluation.")
st.markdown("---")

# Create two columns for inputs
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Candidate Resume")
    uploaded_file = st.file_uploader("Upload PDF Resume", type=["pdf"])

with col2:
    st.subheader("2. Job Description")
    job_description = st.text_area("Paste the Job Description here", height=150)

# Create a big, wide button
if st.button("Evaluate Candidate", type="primary", use_container_width=True):
    if not uploaded_file or not job_description:
        st.error("⚠️ Please upload a resume and provide a job description.")
    else:
        with st.spinner("Site is analyzing the candidate... Please wait."):
            try:
                # Package the file and text to send to FastAPI
                files = {"resume": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                data = {"job_description": job_description}

                # Send the POST request to your backend
                response = requests.post(API_URL, files=files, data=data)

                if response.status_code == 200:
                    result = response.json()
                    st.success("✅ Evaluation Complete!")

                    # --- UI: Display Scores ---
                    st.subheader("📊 Candidate Scores")
                    score_cols = st.columns(4)
                    score_cols[0].metric("Exact Match", f"{result['exact_match']['score']}/100")
                    score_cols[1].metric("Semantic Similarity", f"{result['semantic_similarity']['score']}/100")
                    score_cols[2].metric("Achievement", f"{result['achievement']['score']}/100")
                    score_cols[3].metric("Ownership", f"{result['ownership']['score']}/100")

                    st.markdown("---")

                    # --- UI: Display Final Summary ---
                    st.subheader("📝 Final Summary")
                    st.info(result['final_summary'])

                    st.markdown("---")

                    # --- UI: Display Detailed Reasoning ---
                    st.subheader("🧠 Detailed AI Reasoning")
                    with st.expander("Exact Match Details"):
                        st.write(result['exact_match']['reasoning'])
                    with st.expander("Semantic Similarity Details"):
                        st.write(result['semantic_similarity']['reasoning'])
                    with st.expander("Achievement Details"):
                        st.write(result['achievement']['reasoning'])
                    with st.expander("Ownership Details"):
                        st.write(result['ownership']['reasoning'])

                else:
                    st.error(f"Backend Error: {response.text}")

            except Exception as e:
                st.error(f"Failed to connect to the backend. Is your FastAPI server running? Error: {e}")