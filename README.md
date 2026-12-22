# Mirror Line QC Agent (Phase 2 Prototype)

Ready-to-import starter project for **Google Antigravity IDE**, powering real-time QC logging and troubleshooting for PT. Intan Safety Glass's AL-956 mirror line.

## Quick Start (Local)
1. Open/import this folder in **Antigravity**.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the FastAPI server:
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```
4. In a second terminal, run the sample ingestion tests:
   ```bash
   python test_ingest.py
   ```
5. Check interactive API docs at `http://localhost:8000/docs`.

## Connecting BigQuery & Vertex AI
1. Copy `.env.example` to `.env` and fill in your GCP project ID.
2. Export the environment variables and deploy to Cloud Run using the included `Dockerfile`.
