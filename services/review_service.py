from database.db import get_connection
from cache.redis_cache import delete_cache
from observer.notifier import notifier
from concurrent.futures import ThreadPoolExecutor, as_completed


def validate_rating(rating):
    if rating < 1 or rating > 5:
        raise ValueError("Rating must be between 1 and 5")


def add_review(user_id, media_id, rating, comment):
    # 1️⃣ Validate rating
    try:
        validate_rating(rating)
    except ValueError as e:
        return False, f"❌ {str(e)}"

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1️⃣ Check if user exists
        cursor.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        )
        if not cursor.fetchone():
            return False, "❌ User does not exist"

        # 2️⃣ Check if media exists
        cursor.execute(
            "SELECT id FROM media WHERE id = ?",
            (media_id,)
        )
        if not cursor.fetchone():
            return False, "❌ Media does not exist"

        # 3️⃣ Check if user already reviewed this media
        cursor.execute(
            "SELECT 1 FROM reviews WHERE user_id = ? AND media_id = ?",
            (user_id, media_id)
        )
        if cursor.fetchone():
            return False, "❌ You have already reviewed this media"

        # 4️⃣ Insert review
        cursor.execute(
            """
            INSERT INTO reviews (user_id, media_id, rating, comment)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, media_id, rating, comment)
        )

        conn.commit()

        # 5️⃣ Clear cache
        delete_cache("top_rated_media")

        # 6️⃣ Notify subscribers/favourites (exclude the reviewer)
        notifier.notify(
            media_id,
            f"New review added for Media ID {media_id} by User {user_id}",
            actor_id=user_id
        )

        return True, "✅ Review added successfully"

    finally:
        conn.close()


def add_reviews_concurrent(reviews, max_workers=5):
    """
    Accepts `reviews` as a list of dicts:
      [{"user_id": int, "media_id": int, "rating": int, "comment": str}, ...]

    Processes the reviews concurrently using a thread pool and returns a list
    of results in the same order as the input list: [(True|False, message), ...]
    """
    results = [None] * len(reviews)

    def _worker(idx, rev):
        try:
            return idx, add_review(int(rev["user_id"]), int(rev["media_id"]), int(rev["rating"]), rev.get("comment", ""))
        except Exception as e:
            return idx, (False, f"❌ Exception: {e}")

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = [ex.submit(_worker, i, r) for i, r in enumerate(reviews)]

        for fut in as_completed(futures):
            idx, res = fut.result()
            results[idx] = res

    return results