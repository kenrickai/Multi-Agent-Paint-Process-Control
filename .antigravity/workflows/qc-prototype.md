# Workflow: Mirror Line QC Prototype (Phase 2)

## Goal
Build and run a lightweight Cloud Run FastAPI service + Vertex AI Gemini agent that ingests mirror-line QC logs into BigQuery and answers shop-floor troubleshooting questions grounded in `knowledge/sop_al956_002.md` and `knowledge/fenzi_al956_tds_coa.md`.

## Steps
1. Install dependencies from `requirements.txt`.
2. Start the local FastAPI server:
   `uvicorn api.main:app --reload --port 8000`
3. Run `python test_ingest.py` to verify rule-based alert flags across 5 sample payloads.
4. Once validated, configure `.env` with `GCP_PROJECT_ID`, `BQ_DATASET`, and `BQ_TABLE` for BigQuery and Vertex AI.
5. Deploy to Cloud Run using the provided `Dockerfile`.
