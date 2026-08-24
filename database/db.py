import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "media_review.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    # MEDIA TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            type TEXT NOT NULL
        )
    """)

    # REVIEWS TABLE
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

    # SUBSCRIPTIONS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            user_id INTEGER,
            media_id INTEGER,
            UNIQUE(user_id, media_id)
        )
    """)

    # 🔐 CASE-INSENSITIVE UNIQUE INDEXES (SAFE CREATION)
    # If old duplicate data exists, we silently ignore the error
    # and rely on service-layer validation

    try:
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_lower
            ON users(LOWER(email))
        """)
    except sqlite3.IntegrityError:
        # Existing duplicate emails → ignore, app should not crash
        pass

    try:
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_media_title_lower
            ON media(LOWER(title))
        """)
    except sqlite3.IntegrityError:
        # Existing duplicate titles → ignore, app should not crash
        pass

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("✅ Database created / migrated successfully")
