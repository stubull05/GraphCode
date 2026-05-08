import sqlite3
from pathlib import Path

_HERE = Path(__file__).parent
DB_PATH = str(_HERE / "graph.sqlite")
SCHEMA_PATH = str(_HERE / "schema.sql")


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    with open(SCHEMA_PATH) as f:
        conn.executescript(f.read())
    # Migrate existing DBs: add language column if absent
    cur = conn.cursor()
    existing_cols = {row[1] for row in cur.execute("PRAGMA table_info(nodes)")}
    if "language" not in existing_cols:
        cur.execute("ALTER TABLE nodes ADD COLUMN language TEXT")
    conn.commit()
    conn.close()
