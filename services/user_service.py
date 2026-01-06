from database.db import get_connection


def add_user(name, email):
    conn = get_connection()
    cursor = conn.cursor()

    # Check email uniqueness
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    existing = cursor.fetchone()

    if existing:
        conn.close()
        return False, existing[0]

    cursor.execute(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        (name, email)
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
    """Return a list of media (id, title, type) that the given user has favourited/subscribed to."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT m.id, m.title, m.type
        FROM subscriptions s
        JOIN media m ON s.media_id = m.id
        WHERE s.user_id = ?
        """,
        (user_id,)
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
