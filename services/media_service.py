from database.db import get_connection

def add_media(title, media_type):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO media (title, type) VALUES (?, ?)",
        (title, media_type)
    )

    conn.commit()
    conn.close()


def list_media():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, title, type FROM media")
    rows = cursor.fetchall()

    conn.close()
    return rows


def search_media(title):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title, type FROM media WHERE title LIKE ?",
        (f"%{title}%",)
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
