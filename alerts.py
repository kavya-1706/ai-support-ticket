import csv
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

PROJECT_DIR=Path(__file__).resolve().parent
ALERTS_DIR = PROJECT_DIR / "alert_data"
ALERTS_DIR.mkdir(parents=True, exist_ok=True)
ALERTS_FILE = ALERTS_DIR / "alerts.csv"

# high priority ticket to alert queue
def save_alert(text, category, sentiment, priority):

    file_exists=ALERTS_FILE.exists()
    with open(ALERTS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "alert_id",
                "created_at_utc",
                "ticket_text",
                "category",
                "sentiment",
                "priority",
                "status",
            ],
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "alert_id": str(uuid4()),
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "ticket_text": text,
            "category": category,
            "sentiment": sentiment,
            "priority": priority,
            "status": "pending",
        })