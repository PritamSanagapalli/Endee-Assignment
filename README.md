# ScholarAI — Local RAG Assistant with Endee Vector DB

ScholarAI is a Retrieval-Augmented Generation (RAG) assistant that lets you upload research PDFs and ask questions with grounded answers and citations. It is designed to run 100% locally and for free using Ollama and sentence-transformers, with Endee as the vector database for fast semantic search. Cloud providers (Gemini, OpenAI, Claude) are also supported but optional.

## Features
- Free and local by default: Ollama (Llama 3.2) + sentence-transformers
- Endee Vector DB with fast similarity search and metadata filters
- Smart, section-aware chunking for better retrieval
- Precise citations and source panels in the UI
- Switch LLMs at runtime from the Streamlit sidebar

## Tech Stack
- Vector DB: Endee
- Backend: FastAPI
- Frontend: Streamlit
- Embeddings: sentence-transformers (all-MiniLM-L6-v2, local)
- LLM: Ollama (llama3.2, local). Optional: Gemini, OpenAI, Anthropic

## Architecture
- PDF parsing and section identification: [pdf_parser.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/processors/pdf_parser.py#L6-L31), [identify_sections](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/processors/pdf_parser.py#L33-L70)
- Section-aware chunking: [chunker.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/processors/chunker.py#L42-L103)
- Embeddings (local/cloud): [embeddings.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/services/embeddings.py)
- Endee integration (index, upsert, search): [endee_client.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/services/endee_client.py#L10-L65)
- RAG pipeline orchestration: 
  - Indexing: [rag_engine.py:process_and_index_pdf](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/core/rag_engine.py#L19-L61)
  - Answering: [rag_engine.py:answer_question](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/core/rag_engine.py#L63-L96)
- Citations: [citation.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/core/citation.py#L3-L26)
- UI (upload, settings, chat): [streamlit_app.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/ui/streamlit_app.py)
- API endpoints: [main.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/main.py#L10-L33)

## Requirements
- macOS/Linux/Windows
- Python 3.9+
- Docker + Docker Compose
- Ollama installed with `llama3.2` model pulled

## Quick Start (Local, Free)
1. Install Ollama and pull the Llama 3.2 model:
```bash
ollama pull llama3.2
```
2. Create and configure the environment:
```bash
cp .env.example .env
```
Recommended local settings:
```env
AI_PROVIDER=ollama
EMBEDDING_PROVIDER=local
LLM_MODEL=llama3.2
EMBEDDING_MODEL=all-MiniLM-L6-v2
OLLAMA_BASE_URL=http://localhost:11434
```
3. Install Python dependencies:
```bash
pip install -r requirements.txt
```
4. Start the backend and UI in separate terminals:
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000
streamlit run ui/streamlit_app.py
```
5. Open the UI at: http://localhost:8501

## Docker Compose (Full Stack)
Run the entire stack with one command:
```bash
docker-compose up -d
```
Services:
- Endee DB: http://localhost:8080 (container: scholarai-endee)
- API: http://localhost:8000 (container: scholarai-api)
- UI: http://localhost:8501 (container: scholarai-ui)
- Redis: localhost:6379 (container: scholarai-redis)

Note: In Docker Compose, services communicate on the internal bridge network:
- API uses ENDEE_URL=http://endee:8080
- UI uses API_URL=http://api:8000

## Using the App
- Upload PDFs using the sidebar
- Index papers; the app stores chunks + metadata in Endee
- Select LLM model (Ollama/Gemini/Claude/OpenAI) in Settings
- Ask questions; the app retrieves top-k chunks and answers with citations
- Expand Sources to inspect the retrieved text and sections

## API
Base URL: `http://localhost:8000`

- POST `/upload` — Upload and index a PDF
  - Form-data: `file` (application/pdf)
  - Response: `{"paper_id": "...", "filename": "...", "status": "indexed"}`
  - Code: [main.py:upload_pdf](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/main.py#L10-L21)

- POST `/query` — Ask a question across selected papers
  - JSON:
    ```json
    {
      "question": "What are the main findings?",
      "paper_ids": ["<optional: paper_id>"],
      "model": "llama3.2"
    }
    ```
  - Response:
    ```json
    {
      "answer": "…",
      "sources": [{ "text": "…", "metadata": { "section": "INTRODUCTION", "paper_id": "…", "chunk_index": 0 } }]
    }
    ```
  - Code: [main.py:query_papers](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/main.py#L22-L33)

Sample cURL:
```bash
curl -F "file=@/path/to/paper.pdf" http://localhost:8000/upload
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Summarize the methodology","paper_ids":null,"model":"llama3.2"}'
```

## Configuration
Environment variables (see [config.py](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/config.py)):
- AI_PROVIDER: `ollama` | `google` | `openai` | `anthropic`
- EMBEDDING_PROVIDER: `local` | `google` | `openai`
- ENDEE_URL: Endee API base (default `http://localhost:8080/api/v1`)
- ENDEE_INDEX_NAME: Index name (default `research_papers`)
- LLM_MODEL: e.g., `llama3.2`, `gemini-1.5-flash`, `gpt-4o`, `claude-3-5-sonnet-20240620`
- EMBEDDING_MODEL: e.g., `all-MiniLM-L6-v2` (local)
- OLLAMA_BASE_URL: default `http://localhost:11434`
- Optional cloud keys: `GOOGLE_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`

Runtime model override:
- The UI sets `model` per request
- The backend respects `model_override` in [LLMService](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/services/llm_service.py#L23-L80)

## RAG Pipeline Details
Indexing a PDF:
1. Parse text and metadata
2. Identify sections (Introduction/Methods/Results/etc.)
3. Chunk by sections with overlap
4. Embed chunks to vectors
5. Create/ensure index and upsert vectors + rich metadata
- Code: [process_and_index_pdf](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/core/rag_engine.py#L19-L61)

Answering a question:
1. Embed the question
2. Search Endee with optional paper_id filters
3. Build context from top-k chunks
4. Generate answer with citations using the chosen LLM
- Code: [answer_question](file:///Users/pritam/Documents/Pritam/Company%20Applications/Endee/Endee-Assignment/src/core/rag_engine.py#L63-L96)

## Troubleshooting
- 404 model not found (Gemini): Pick a valid model or use Ollama
- 429 quota exceeded (Gemini): Switch to the free local stack
- ModuleNotFoundError: Run `pip install -r requirements.txt`
- ConnectTimeout to API: Ensure the backend is running on port 8000
- Endee not reachable: Start Docker Desktop; run `docker-compose up -d` and check `docker ps`
- UI cannot reach API: Set `API_URL` env or use default `http://localhost:8000`

## Security & Privacy
- With `AI_PROVIDER=ollama` and `EMBEDDING_PROVIDER=local`, data stays on your machine
- Switching to cloud providers sends prompts/chunks to the provider; use only if acceptable for your data

## Project Structure
- `src/core/`: RAG engine and citations
- `src/services/`: Endee client, LLM, embeddings
- `src/processors/`: PDF parsing and chunking
- `src/models/`: Request/response models
- `ui/`: Streamlit frontend
- `docker-compose.yml`: Full-stack orchestration

## License
MIT (add a LICENSE file if publishing publicly)
