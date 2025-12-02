# Connecticut Municipal Jobs Widget

An MVP full-stack app for browsing and previewing autofill data for Connecticut municipal job postings. The backend is FastAPI + SQLite, and the frontend is a Vite + React UI with an embeddable widget suitable for Carrd.

## Project Structure

```
backend/
  app/
    main.py            # FastAPI app + API routes
    models.py          # SQLAlchemy models
    schemas.py         # Pydantic schemas
    crud.py            # Database helpers
    importer.py        # CSV import helper
    scraper.py         # Simple scraper/ATS detection
  manage.py            # Typer CLI for import/scrape/seeding
  requirements.txt
frontend/
  index.html           # Main app entry
  widget.html          # Iframe-friendly widget page
  public/widget.js     # Vanilla JS drop-in widget snippet
  src/                 # React components
sample_data/
  municipalities_sample.csv
```

## Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the API locally:

```bash
uvicorn app.main:app --reload --app-dir backend
```

The API will default to SQLite at `backend/ctjobs.db`. Tables are created automatically at startup.

## Import Municipalities from CSV

Use the provided sample or your own spreadsheet (headers are flexible: `name`, `website_url`, `careers_url`, `system_type`, `notes`).

```bash
python backend/manage.py import_csv sample_data/municipalities_sample.csv
```

## Seed Sample Data

A small dataset is available for quick testing:

```bash
python backend/manage.py seed_sample
```

## Run the Scraper

This minimal scraper iterates municipality career pages, detects a couple ATS patterns (NEOGOV, Munis, ClearGov), and captures simple HTML lists.

```bash
python backend/manage.py scrape_jobs
```

## API Endpoints

- `GET /api/municipalities`
- `GET /api/jobs` (filters: `municipality_id`, `keyword`, `employment_type`)
- `GET /api/jobs/{job_id}`
- `POST /api/profile` (creates/updates by email)
- `GET /api/profile/{id}`
- `POST /api/autofill-preview` → `{ profile_id, job_id }` returns canonical fields + form mapping (if present).

Health check: `GET /health`.

## Frontend Setup

```bash
cd frontend
npm install
npm run dev    # starts Vite dev server
npm run build  # outputs to frontend/dist
```

Serve the built frontend through FastAPI by building first; `app.main` will mount `frontend/dist` automatically when the folder exists.

### Main App Features
- Job browser with filters and detail view
- Profile editor for reusable autofill data
- Autofill preview generator that maps profile fields to municipal forms/ATS mappings

### Widget Options (for Carrd or any static page)

**Option A: Iframe**

```html
<iframe src="https://YOURDOMAIN.com/widget" style="width: 100%; min-height: 400px; border: none;"></iframe>
```

`/widget` loads the lightweight React widget UI.

**Option B: Inline JS Snippet**

Add a container and load the script:

```html
<div id="ct-jobs-widget"></div>
<script src="https://YOURDOMAIN.com/widget.js"></script>
```

`widget.js` renders a compact listing that queries `/api/jobs` on your hosted backend and links back to the full app.

## Notes & Extensibility

- The scraper includes a NEOGOV example; extend `scraper.py` with additional parsers for other ATS vendors.
- `form_mappings` are available for mapping profile fields to specific form field names; extend via database seed or admin tools as needed.
- No production auth is included—intended for quick demos and internal use.
