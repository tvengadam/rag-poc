# RAG POC: chat with a PDF

FastAPI + LangChain + Chroma + Gemini, with a Next.js frontend.

## Before you start
- Python 3.11 or newer (`python --version`)
- Node.js 20.9 or newer (`node --version`)
- Git and VS Code
- A free Gemini API key from https://aistudio.google.com/apikey

## Step 1: Open the project
Unzip, then open the `rag-poc` folder in VS Code.

## Step 2: Backend (terminal 1)

    cd backend
    python -m venv .venv

Activate it:

    .venv\Scripts\activate          # Windows
    source .venv/bin/activate       # Mac / Linux

Install and configure:

    pip install -r requirements.txt
    copy .env.example .env          # Windows
    cp .env.example .env            # Mac / Linux

Open `.env`, paste your key, save. Then run:

    python main.py

Check http://localhost:8000/health shows {"status":"ok"}.
API docs are at http://localhost:8000/docs.

## Step 3: Frontend (terminal 2)

    cd frontend
    npm install
    npm run dev

Open http://localhost:3000. If you need another backend URL, copy
`.env.local.example` to `.env.local` and edit it.

## Step 4: Test
1. Upload a small text PDF (2 to 5 pages, nothing confidential).
2. Ask something that is in it. You should see a streamed answer and page numbers.
3. Ask something that is not in it. It should say it couldn't find it.

## Step 5: Push to GitHub
Create an empty repo on GitHub, then from the `rag-poc` folder:

    git init
    git add .
    git commit -m "RAG POC"
    git branch -M main
    git remote add origin https://github.com/<you>/rag-poc.git
    git push -u origin main

`.env` is in `.gitignore`. Never commit your API key.

## Common problems
| Problem | Fix |
|---|---|
| `google_api_key Field required` | `.env` is missing, or you ran from outside `backend` |
| 502 on upload or chat | Read the backend terminal. Usually a wrong key or a rate limit (429) |
| Model not found | Set `CHAT_MODEL=gemini-3.8-flash` in `.env` |
| PowerShell blocks activate | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| Browser shows CORS error | Use `localhost:3000`, not `127.0.0.1:3000` |

## How it works (say this in the interview)
Upload: `api/upload.py` -> `services/ingestion.py` (read pages, split) -> `services/vector_store.py` (embed, store).

Question: `api/chat.py` -> `vector_store.search` (top 4 chunks of that document) -> `services/retrieval.py` (prompt + Gemini, streamed).

## Likely live tasks
| Task | Where to change |
|---|---|
| Chunk size, overlap, top k | `.env` (CHUNK_SIZE, CHUNK_OVERLAP, TOP_K), then upload again |
| Answer tone or format | `services/prompts.py` |
| Switch model | `CHAT_MODEL` in `.env` |
| Switch LLM provider | `get_llm()` in `services/retrieval.py` |
| Add DOCX or TXT | add a loader in `services/ingestion.py`, relax the check in `api/upload.py` |
| Add reranking | in `vector_store.search`: fetch more chunks, rerank, keep top k |
| Add chat history | send history in `ChatRequest`, add it to `qa_prompt` |

## Known limits (mention these yourself)
No login, no scanned PDF (OCR) support, no chat memory, local vector store,
and page citations show what was retrieved, not proof of each sentence.
