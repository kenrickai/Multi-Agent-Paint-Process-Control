import os
from typing import Any, Dict, List

from api.database import insert_raw_telemetry, list_raw_telemetry

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
BQ_DATASET = os.getenv("BQ_DATASET", "mirror_qc")
BQ_TABLE = os.getenv("BQ_TABLE", "line_telemetry")


def insert_telemetry(row: Dict[str, Any]) -> str:
    """Inserts telemetry into BigQuery if configured, and always persists locally in SQLite."""
    if GCP_PROJECT_ID:
        try:
            from google.cloud import bigquery

            client = bigquery.Client(project=GCP_PROJECT_ID)
            table_id = f"{GCP_PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"
            errors = client.insert_rows_json(table_id, [row])
            if errors:
                raise RuntimeError(f"BigQuery insert errors: {errors}")
            insert_raw_telemetry(row)
            return "bigquery"
        except Exception as e:
            insert_raw_telemetry(row)
            return f"sqlite_fallback (bq error: {e})"
    else:
        insert_raw_telemetry(row)
        return "sqlite_local"


def get_recent_telemetry(limit: int = 10) -> List[Dict[str, Any]]:
    """Returns recent telemetry records from persistent SQLite storage."""
    return list_raw_telemetry(limit=limit)
