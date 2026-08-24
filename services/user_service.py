from database.db import get_connection


def add_user(name, email):
    if not email or not email.strip():
        return False, "Email cannot be empty"

    email_clean = email.strip().lower()
    name_clean = name.strip()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE LOWER(email) = ?",
        (email_clean,)
    )
    existing = cursor.fetchone()

    if existing:
        conn.close()
        return False, existing[0]

    cursor.execute(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        (name_clean, email_clean)
    )

    user_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return True, user_id


def list_users():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, email FROM users")
    users = cursor.fetchall()

    conn.close()
    return users


def list_favorites(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT m.id, m.title, m.type
        FROM subscriptions s
        JOIN media m ON s.media_id = m.id
        WHERE s.user_id = ?
    """, (user_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows
