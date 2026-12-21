# saves and loads user settings with sqlite

import sqlite3

DB_FILE = "morning_brief.db"


def create_table():
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id TEXT PRIMARY KEY, "
        "name TEXT, "
        "zip TEXT, "
        "trains TEXT)"
    )
    conn.commit()
    conn.close()


def save_user(user_id, name, zip_code, trains):
    # trains comes in as a list like ["Q", "6"] and gets saved as "Q,6"
    # INSERT OR REPLACE so the same function works for setup and settings
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        "INSERT OR REPLACE INTO users (id, name, zip, trains) VALUES (?, ?, ?, ?)",
        (user_id, name, zip_code, ",".join(trains)),
    )
    conn.commit()
    conn.close()


def get_user(user_id):
    conn = sqlite3.connect(DB_FILE)
    row = conn.execute(
        "SELECT name, zip, trains FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()

    if row is None:
        return None

    return {
        "name": row[0],
        "zip": row[1],
        "trains": row[2].split(","),
    }
