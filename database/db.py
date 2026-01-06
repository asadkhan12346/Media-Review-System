import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "media_review.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def column_exists(cursor, table, column):
    cursor.execute(f"PRAGMA table_info({table})")
    return column in [row[1] for row in cursor.fetchall()]


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # USERS TABLE (base)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    # MIGRATION: add email if missing
    if not column_exists(cursor, "users", "email"):
        cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
        conn.commit()

    # UNIQUE email
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email
        ON users(email)
    """)

    # MEDIA TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            type TEXT NOT NULL,
            UNIQUE(title)   
        )
    """)

    # REVIEWS TABLE (one review per user per media)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            media_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT,
            UNIQUE(user_id, media_id)
        )
    """)

        # 🔔 SUBSCRIPTIONS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            user_id INTEGER,
            media_id INTEGER,
            UNIQUE(user_id, media_id)
        )
    """)


    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("✅ Database created / migrated successfully")
