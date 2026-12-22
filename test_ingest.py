import urllib.request
import json

BASE_URL = "http://localhost:8000"

samples = [
    {
        "station": "paint_booth",
        "batch_id": "264017",
        "source": "manual_log",
        "metrics": {"ambient_temp_c": 39.0, "nk_viscosity_sec": 26.0, "paint_batch_kg": 130, "xylene_added_l": 11.5, "pre_paint_pinpoints": 0},
        "notes": "Normal 130kg batch at 39C",
    },
    {
        "station": "paint_booth",
        "batch_id": "263824",
        "source": "manual_log",
        "metrics": {"ambient_temp_c": 39.5, "nk_viscosity_sec": 22.0, "paint_batch_kg": 130, "xylene_added_l": 28.0, "pre_paint_pinpoints": 0},
        "notes": "Double-dilution test case",
    },
    {
        "station": "sputter_exit",
        "batch_id": "264017",
        "source": "manual_log",
        "metrics": {"pre_paint_pinpoints": 5, "post_paint_pinpoints": 5},
        "notes": "Pre-paint dots visible before Pisau Cat",
    },
    {
        "station": "paint_booth",
        "batch_id": "264017",
        "source": "manual_log",
        "metrics": {"ambient_temp_c": 38.5, "nk_viscosity_sec": 26.5, "paint_batch_kg": 80, "xylene_added_l": 7.2},
        "notes": "Normal 80kg top-up",
    },
    {
        "station": "oven_chamber_4",
        "batch_id": "264017",
        "source": "esp32_sensor",
        "metrics": {"oven_chamber4_temp_c": 78.0},
        "notes": "Simulated IoT sensor alert",
    },
]

for i, sample in enumerate(samples, 1):
    req = urllib.request.Request(
        f"{BASE_URL}/telemetry",
        data=json.dumps(sample).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        print(f"Sample {i}:", json.loads(resp.read().decode("utf-8")))
