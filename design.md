# System Design & Architecture

## 🏗️ High-Level Architecture
This project follows a decoupled client-server architecture, splitting the user interface from the heavy AI processing logic.

1.  **Client/UI (Streamlit):** Handles file uploads, accepts job descriptions, and renders the JSON evaluation scores in a user-friendly dashboard.
2.  **API Gateway (FastAPI):** Serves as the central orchestrator, receiving requests from the UI, validating the inputs, and handling server errors.
3.  **Data Extraction Layer (`pdfplumber`):** Converts the uploaded binary PDF files into raw, readable text.
4.  **AI Orchestration (LangChain + Gemini):** Manages the prompt engineering, communicates with the Google Gemini API, and enforces strict output parsing using Pydantic.

## 🔄 Data Flow
1. User uploads a PDF and enters a JD via the **Streamlit UI**.
2. Streamlit sends a `POST` request with a multipart form-data payload to the **FastAPI `/evaluate` endpoint**.
3. The API passes the PDF to `pdfplumber`, which extracts a single text string.
4. The resume text and JD are injected into a **LangChain Prompt Template**.
5. The prompt is sent to **Google Gemini**.
6. Gemini returns a raw string, which LangChain's `PydanticOutputParser` instantly converts into a validated JSON object (matching our `CandidateEvaluation` model).
7. FastAPI returns the JSON back to the Streamlit UI.
8. Streamlit maps the JSON keys to visual scorecards and expander widgets.

## 🛠️ Tech Stack Choices
* **FastAPI:** Chosen for its native asynchronous capabilities, speed, and automatic Swagger documentation. It's the modern standard for Python APIs.
* **LangChain:** Selected to easily chain the prompt, model, and output parser together. It drastically simplifies prompt engineering and enforces JSON schemas natively.
* **Google Gemini (Flash Preview):** Chosen for its large context window, fast reasoning capabilities, and ease of integration.
* **Streamlit:** Used to rapidly prototype a "Significant Plus" interactive UI without needing to write separate React/Node.js boilerplate.
* **pdfplumber:** Preferred over PyPDF2 for its superior accuracy in handling complex layouts and tables within resumes.