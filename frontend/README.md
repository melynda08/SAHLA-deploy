# SAHLA frontend prototype

This is the current static HTML/CSS/JavaScript frontend from the `frontend` branch. It is intentionally kept separate from `presentation/`.

## Run locally

From the repository root, start the API:

```bash
cd backend
../.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal, serve this directory:

```bash
cd frontend
python3 -m http.server 3000
```

Open <http://localhost:3000>. The API base URL is currently set in `index.html` to `http://localhost:8000/api/v1`; the backend's default CORS origin is `http://localhost:3000`.

The frontend is a static prototype and has no npm build step. Some P1 screens (deadlines and signature) are present in the UI but their backend endpoints are not implemented yet. Live AI requires a privately supplied Gemini API key in the repository-root `.env`; never commit that file.
