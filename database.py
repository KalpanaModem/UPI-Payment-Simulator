import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "payflow.db"


def get_db():
    DB_PATH.parent.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    conn = get_db()

    try:
        schema = BASE_DIR / "sql" / "schema.sql"

        with open(schema, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Database created successfully!")