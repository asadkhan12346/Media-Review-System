from database.db import get_connection


# ---------------- TOP RATED ---------------- #

def get_top_rated(limit_per_type: int = 1):
    """
    Returns top-rated media per category (movie, song, webshow).
    """

    query = """
        SELECT media_id, title, type, avg_rating
        FROM (
            SELECT
                m.id AS media_id,
                m.title,
                m.type,
                ROUND(AVG(r.rating), 2) AS avg_rating,
                ROW_NUMBER() OVER (
                    PARTITION BY m.type
                    ORDER BY AVG(r.rating) DESC
                ) AS rank_in_type
            FROM media m
            JOIN reviews r ON r.media_id = m.id
            GROUP BY m.id, m.title, m.type
        )
        WHERE rank_in_type <= ?
        ORDER BY type, avg_rating DESC
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(query, (limit_per_type,))
        return cursor.fetchall()
    finally:
        conn.close()


# ---------------- PERSONALIZED RECOMMENDATION ---------------- #

def recommend_for_user(user_id: int, limit: int = 5):
    """
    ULTRA-STRICT recommendation:
    Recommend media ONLY based on the LAST reviewed media type.

    Rules:
    - Take ONLY the most recent review
    - Recommend SAME media type
    - Exclude already reviewed media
    - No fallback, no mixing
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1️⃣ Get LAST reviewed media type
        cursor.execute("""
            SELECT m.type
            FROM reviews r
            JOIN media m ON r.media_id = m.id
            WHERE r.user_id = ?
            ORDER BY r.id DESC
            LIMIT 1
        """, (user_id,))

        row = cursor.fetchone()

        # User has no reviews
        if not row:
            return []

        last_type = row[0]   # ONLY ONE TYPE

        # 2️⃣ Recommend ONLY same-type, unreviewed media
        cursor.execute("""
            SELECT
                m.id,
                m.title,
                m.type,
                ROUND(AVG(r.rating), 2) AS avg_rating
            FROM media m
            JOIN reviews r ON m.id = r.media_id
            WHERE m.type = ?
              AND m.id NOT IN (
                  SELECT media_id
                  FROM reviews
                  WHERE user_id = ?
              )
            GROUP BY m.id
            ORDER BY avg_rating DESC
            LIMIT ?
        """, (last_type, user_id, limit))

        return cursor.fetchall()

    finally:
        conn.close()
