# AI Legal Document Action Agent

A premium, full-stack AI-powered legal document processing agent designed to synthesize complex legal documents, extract risks, list responsibilities, and analyze overall safety.

## 🏗️ Architectural Overview
- **Frontend Framework**: Next.js 14+ (App Router)
- **Styling**: Tailwind CSS & Framer Motion for animations
- **Component Library**: custom shadcn/ui integration for cards, progress badges, scroll areas.
- **Backend API**: Python FastAPI providing async document routing.
- **AI Processing Pipeline**: 
  - **Parsing**: `PyPDFLoader` for `.pdf`, `Docx2txtLoader` for `.docx`, `TextLoader` for vanilla text. OCR integrations mapped alongside.
  - **Chunking**: `RecursiveCharacterTextSplitter` preventing LLM token limits string breaks over 30K length bodies.
  - **Extraction**: `Langchain` enforcing JSON Object extraction logic to Groq (`mixtral-8x7b-32768`).

---

## 💻 1. Prerequisites
- **Node.js**: (v18 or higher) for the frontend
- **Python**: (v3.10 or higher) for the backend

---

## ⚙️ 2. Setting Up the Backend

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create a Python Virtual Environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment:**
   - **Windows:**
     ```bash
     .\venv\Scripts\activate
     ```
   - **Mac/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install Python Libraries:**
   ```bash
   pip install -r requirements.txt
   pip install langchain-text-splitters
   ```

5. **Set up your AI API Key:**
   The backend uses Groq for document parsing.
   - **Windows (PowerShell):** `$env:GROQ_API_KEY="your-groq-key-here"`
   - **Mac/Linux:** `export GROQ_API_KEY="your-groq-key-here"`

6. **Run the Backend Server:**
   ```bash
   uvicorn main:app --reload
   ```
   *The backend API will run natively on http://localhost:8000.*

---

## 🎨 3. Setting Up the Frontend

1. **Open a new terminal session and navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install Node Libraries:**
   ```bash
   npm install
   ```

3. **Run the Frontend UI Server:**
   ```bash
   npm run dev
   ```
   *The UI application bounds to http://localhost:3000.*

---

## 🚀 4. Deployment Notes
- **Hosting the Backend**: FastAPI can be bundled using Docker (via `Dockerfile`) scaling via Gunicorn workers mapping to local `8000` port, deployable on services like Render, AWS ECS, or Google Cloud Run. Ensure `GROQ_API_KEY` is securely injected as Environment Secrets.
- **Hosting the Frontend**: You can instantly deploy the Next.js `frontend` directory via Vercel. Ensure to overwrite `http://localhost:8000` inside production environment variables directly to the cloud URL you hosted your FastAPI.

---

## 🔍 5. Application Usage Flow
1. Load `http://localhost:3000` inside your Web Browser.
2. The interactive Dashboards prompts for `.pdf`, `.docx`, or `.txt` clauses. Drop any file here.
3. Once accepted, AI generates a "2-Minute Read", Overall safety score out of 100%, and structured risk lists.
4. Using the Sidebar, you can hop between the actual Document Viewer (where parsed text is rendered natively alongside key risks) or the Chat Copilot (To directly speak to ChatGPT-styled AI using context from the document you just fed it).
