
import sqlite3
import json
import hashlib

from pathlib import Path
from datetime import datetime, timezone


DB_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "results"
    / "receipts.db"
)


def initialize_database():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_hash TEXT NOT NULL UNIQUE,
                source_file TEXT NOT NULL,
                company TEXT NOT NULL,
                date TEXT NOT NULL,
                address TEXT NOT NULL,
                total TEXT NOT NULL,
                ai_prediction TEXT NOT NULL,
                validation_issues TEXT NOT NULL,
                status TEXT NOT NULL,
                approved_at TEXT NOT NULL
            )
        """)


def save_receipt(
    image_path,
    approved_receipt,
    ai_prediction,
    validation_issues
):

    initialize_database()

    image_path = Path(image_path)

    document_hash = hashlib.sha256(
        image_path.read_bytes()
    ).hexdigest()

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute("""
            INSERT INTO receipts (
                document_hash,
                source_file,
                company,
                date,
                address,
                total,
                ai_prediction,
                validation_issues,
                status,
                approved_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(document_hash) DO NOTHING
        """, (
            document_hash,
            image_path.name,
            approved_receipt["company"],
            approved_receipt["date"],
            approved_receipt["address"],
            approved_receipt["total"],
            json.dumps(ai_prediction),
            json.dumps(validation_issues),
            "APPROVED",
            datetime.now(timezone.utc).isoformat()
        ))

        return cursor.rowcount == 1


def get_receipts():

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        records = connection.execute(
            "SELECT * FROM receipts ORDER BY id"
        ).fetchall()

        return [dict(record) for record in records]


if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully.")
    print("Database location:", DB_PATH)

    print(json.dumps(get_receipts(), indent=4))
