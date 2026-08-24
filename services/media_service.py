from database.db import get_connection
from factory.media_factory import MediaFactory
import sqlite3


def add_media(title, media_type):
    # 1️⃣ Validate title
    if not title or not title.strip():
        return False, "Media title cannot be empty"

    title_clean = title.strip()
    title_normalized = title_clean.lower()

    # 2️⃣ Validate media type
    if not media_type:
        return False, "Media type is required"

    media_type = media_type.strip().lower()
    allowed_types = {"movie", "song", "webshow"}

    if media_type not in allowed_types:
        return False, f"Invalid media type. Allowed: {allowed_types}"

    conn = get_connection()
    cursor = conn.cursor()

    # 3️⃣ Case-insensitive duplicate check
    cursor.execute(
        "SELECT id FROM media WHERE LOWER(title) = ?",
        (title_normalized,)
    )
    existing = cursor.fetchone()

    if existing:
        conn.close()
        return False, existing[0]

    # 4️⃣ Factory creation
    media_obj = MediaFactory.create(title_clean, media_type)

    # 5️⃣ Safe insert (no SQL error leaks)
    try:
        cursor.execute(
            "INSERT INTO media (title, type) VALUES (?, ?)",
            (title_normalized, media_obj.get_type())
        )
        media_id = cursor.lastrowid
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        conn.close()
        return False, "Media already exists"
    except Exception:
        conn.rollback()
        conn.close()
        return False, "Failed to add media"

    conn.close()
    return True, media_id


def list_media():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, title, type FROM media")
    rows = cursor.fetchall()

    conn.close()
    return rows


def search_media(title):
    if not title:
        return []

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title, type FROM media WHERE LOWER(title) LIKE ?",
        (f"%{title.lower()}%",)
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
