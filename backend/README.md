# SAHLA backend

Run all backend commands from this directory. The project virtual environment is at the repository root and uses Python 3.12.

```bash
# Start the API
../.venv/bin/python -m uvicorn app.main:app --reload

# Run backend tests
../.venv/bin/python -m pytest -q

# Lint and format checks
../.venv/bin/ruff check app tests
../.venv/bin/ruff format --check app tests

# Validate the shared contract (do not edit it without Moncef's approval)
../.venv/bin/openapi-spec-validator ../contract/openapi.yaml
```

Install dependencies from this directory with:

```bash
../.venv/bin/uv pip install --python ../.venv/bin/python -r requirements-dev.txt
```

## Backend integration boundary

Document analysis is orchestrated by `POST /cases/{case_code}/documents/{document_id}/analyze`. The OCR/AI implementation is supplied through `app.state.extraction_provider`, which must implement the async `extract_document(files, procedure)` interface in `app/services.py` and return raw extraction fields. The backend validates that response, masks sensitive numbers, computes ISO dates itself, persists the extraction, and recomputes the deterministic verdict. The backend never trusts model-provided ISO dates.

The shared OpenAPI contract remains version 1.0.1 and has not been changed by this branch.
