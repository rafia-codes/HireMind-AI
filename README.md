# HireMind AI — Semantic Job Matching & Recruitment Assistant

HireMind AI is an educational MVP that demonstrates candidate-to-job semantic matching, ranking, a FastAPI backend, SQL persistence and an optional LLM tool-calling assistant.

## What it does

- Stores job listings and candidate profiles in a relational database.
- Creates text embeddings for job descriptions and candidate profiles using Sentence Transformers (`all-MiniLM-L6-v2`).
- Ranks jobs using cosine similarity, with a small preferred-location bonus.
- Exposes REST APIs through FastAPI.
- Offers an optional LLM assistant with a `search_jobs` tool.
- Stores recent chat messages as basic conversation history.
- Includes a small evaluation script.

## Important honesty about the MVP

- The included job records are **sample/demo data**, not live vacancies.
- The application does not crawl job boards or verify that listings are open.
- If `OPENAI_API_KEY` is not configured, chat uses a local semantic-search fallback. It is not an LLM agent in that mode.
- The embedding service uses Sentence Transformers when it can load the model. Its fallback is TF-IDF, which is lexical rather than semantic. Check the startup logs and test the embedding model before describing a deployment as semantic search.
- Embeddings are stored as JSON text and compared in Python; pgvector is not used.
- This is a small prototype, not a production-scale hiring platform. Do not upload sensitive personal information.

## Run locally

Python 3.11 is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000. API documentation: http://127.0.0.1:8000/docs

The first Sentence Transformers run may download the model and take time. If model download is unavailable, the code falls back to TF-IDF. For a real semantic-search demo, ensure the model loads successfully.

## Test the flow

1. Open the app and use the prefilled demo profile, or enter your own skills.
2. Click **Find matching jobs**.
3. Inspect the ranked list and match scores.
4. To use chat, submit a recommendation request first so the candidate profile is saved.
5. Ask the assistant to find a type of job.
6. Try the API docs at `/docs`:
   - `GET /health`
   - `GET /api/jobs`
   - `POST /api/jobs`
   - `POST /api/recommend`
   - `POST /api/chat`

Example candidate JSON:

```json
{
  "email": "student@example.com",
  "skills": "Python, SQL, FastAPI, React",
  "experience": "Fresher",
  "preferred_role": "Backend developer",
  "interests": "AI applications and APIs",
  "location": "Remote"
}
```

## Enable the LLM tool-calling assistant

Copy `.env.example` to `.env`, add a valid API key and set the variables. Restart the server. Never commit `.env` or expose the API key in frontend code.

The assistant may call `search_jobs`, which retrieves and ranks jobs using the saved candidate profile and request. If the API call fails, the endpoint returns an error message and semantic recommendations remain available separately.

## Database

By default the app uses SQLite (`hiremind.db`). To use PostgreSQL, set `DATABASE_URL` in the hosting environment. The app accepts a standard PostgreSQL URL. On managed hosts, use their internal database URL where available.

## Deployment (Render)

1. Push this repository to GitHub.
2. Create a new **Web Service** on Render and connect the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables:
   - `OPENAI_API_KEY` (optional)
   - `OPENAI_MODEL` (optional)
   - `DATABASE_URL` (recommended: managed PostgreSQL)
6. Deploy, then test `/health`, `/api/jobs`, the homepage and a recommendation request.

A free web-service filesystem may be ephemeral. Use managed PostgreSQL if you need records to survive redeploys/restarts. The first model download can make cold starts slower.

## Evaluation

Run:

```bash
python -m backend.evaluation.evaluate
```

This is a tiny illustrative smoke evaluation over a small hand-labelled set. It is not a statistically meaningful benchmark.

## Architecture

```text
Browser
  |
  v
FastAPI routes
  |--------------------|
  v                    v
Candidate/job DB     Assistant
  |                    |
  v                    v
Embedding + search   Optional LLM tool call
  |                    |
  v                    v
Cosine ranking <--- search_jobs tool
  |
  v
Ranked recommendations
```

## Before presenting this project

- Verify Sentence Transformers loaded; do not call TF-IDF fallback semantic embeddings.
- Configure and test an LLM API key before claiming LLM tool calling works.
- Explain the demo-data limitation.
- Be able to explain embeddings, cosine similarity, ranking, database schema, REST APIs and tool calling.
- Do not claim production use, real job-board integration or measured model quality unless you have implemented and verified those.
