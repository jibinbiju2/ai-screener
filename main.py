import os
import pdfplumber
from io import BytesIO
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from dotenv import load_dotenv

# LangChain & Google Gemini Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

# Import the models we created in models.py
from models import CandidateEvaluation

# 1. Load Environment Variables
# This securely reads the GEMINI_API_KEY from your .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Safety check so the server crashes immediately if the key is missing
if not api_key:
    raise ValueError("GEMINI_API_KEY not found! Please check your .env file.")

app = FastAPI(title=" AI Resume Screener", version="1.0")

# 2. Initialize the AI Brain (Gemini)
# Now that we have a valid key, the standard model name will work perfectly!
llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview", # <--- Use the exact name from your list
    google_api_key=api_key
)
# 3. Setup the Output Parser
# This forces the AI to reply in perfect JSON matching our models.py
parser = PydanticOutputParser(pydantic_object=CandidateEvaluation)

def extract_text_from_pdf(file: UploadFile):
    """Reads an uploaded PDF and returns its raw text content."""
    try:
        file_bytes = file.file.read()
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {str(e)}")

@app.get("/")
def health_check():
    return {"status": "Active", "message": "Jaano AI Screener is Online and Ready!"}

@app.post("/evaluate", response_model=CandidateEvaluation)
async def evaluate_candidate(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    # Step 1: Extract text from the PDF
    resume_text = extract_text_from_pdf(resume)
    print(f"DEBUG: Successfully read {len(resume_text)} characters from the PDF.")
    
    # Step 2: Create the AI Prompt
    prompt_template = ChatPromptTemplate.from_template(
        "You are an expert technical recruiter. Evaluate the following candidate based on the job description.\n"
        "Job Description: {jd}\n"
        "Candidate Resume: {resume}\n\n"
        "{format_instructions}"
    )
    
    # Step 3: Combine everything and run the AI
    chain = prompt_template | llm | parser
    
    try:
        print("DEBUG: Sending data to Gemini AI...")
        # Get the real evaluation from Gemini
        response = chain.invoke({
            "jd": job_description,
            "resume": resume_text,
            "format_instructions": parser.get_format_instructions()
        })
        print("DEBUG: Successfully received response from Gemini!")
        return response
        
    except Exception as e:
        print(f"AI Error: {e}")
        raise HTTPException(status_code=500, detail=f"The AI failed to process the evaluation: {str(e)}")