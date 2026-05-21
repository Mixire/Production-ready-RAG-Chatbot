# Enterprise-Grade Document Intelligence System

A production-ready RAG (Retrieval-Augmented Generation) system designed for deep technical document analysis. Featuring a modern Google-inspired UI, multi-agent routing, and high-precision two-stage retrieval.

## 🚀 Key Features

*   **Multi-Format Ingestion:** Seamlessly parse and index PDF, DOCX, and TXT files using Unstructured.io.
*   **Two-Stage Retrieval:**
    *   **Stage 1:** Semantic search using ChromaDB and `all-MiniLM-L6-v2`.
    *   **Stage 2:** High-precision reranking with `BGE-Reranker-Base` for maximum relevance.
*   **Agentic Intelligence:**
    *   **Factual QA:** Strict context-adherent answering with verifiable citations.
    *   **Calculations:** Safe Python-based sandbox for mathematical queries and unit conversions.
    *   **Summarization:** Map-reduce strategy for comprehensive document overviews.
*   **Modern UI:** A clean, responsive interface inspired by Google Stitch/NotebookLM, featuring:
    *   **Interactive Document Preview:** Scroll through your source documents directly in the browser.
    *   **Dual-Theme:** Fully functional Light and Dark modes.
    *   **Source Citations:** Transparent mapping of answers to specific source chunks.

## 🛠 Tech Stack

*   **Backend:** FastAPI, LangChain, ChromaDB, Sentence-Transformers, Pydantic.
*   **Frontend:** React (Vite), TailwindCSS, Lucide Icons.
*   **LLM:** Integrated with Gemini (or local Llama 3 via Ollama).

## 📥 Installation

### Prerequisites
*   Python 3.10+
*   Node.js 18+

### 1. Backend Setup
```bash
cd enterprise_rag_system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Frontend Setup
```bash
cd enterprise_rag_system/frontend
npm install
```

### 3. Environment Configuration
Create a `.env` file in the `enterprise_rag_system` root (refer to `.env.example`):
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

## 🏃‍♂️ How to Run

### Start Backend
```bash
# From the enterprise_rag_system directory
source venv/bin/activate
uvicorn backend.main:app --port 8000 --reload
```

### Start Frontend
```bash
# From the enterprise_rag_system/frontend directory
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

## 🧪 Testing
The system includes a robust suite of unit and integration tests:
```bash
source venv/bin/activate
python3 -m pytest tests/unit/ tests/integration/
```

---
*Note: For the best experience, ensure your Gemini API key has access to the `gemini-2.5-flash` model.*
