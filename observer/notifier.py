from database.db import get_connection


class Notifier:
    """
    Observer Pattern implementation.
    Handles subscriptions and notifications.
    """

    def subscribe(self, user_id, media_id):
        """
        Subscribe a user to a media.
        Returns:
            True  -> if subscription is new
            False -> if user already subscribed
        """
        conn = get_connection()
        cursor = conn.cursor()

        # Check if already subscribed
        cursor.execute("""
            SELECT 1 FROM subscriptions
            WHERE user_id = ? AND media_id = ?
        """, (user_id, media_id))

        exists = cursor.fetchone()

        if exists:
            conn.close()
            return False

        # Insert new subscription
        cursor.execute("""
            INSERT INTO subscriptions (user_id, media_id)
            VALUES (?, ?)
        """, (user_id, media_id))

        conn.commit()
        conn.close()
        return True

    def notify(self, media_id, message, actor_id=None):
        """
        Notify all users subscribed to a media (treated as favourites).
        Only users who have subscribed/favourited the media will be notified.
        If `actor_id` is provided, that user will be excluded (so users
        don't get notified about their own actions).
        """
        conn = get_connection()
        cursor = conn.cursor()

        if actor_id is None:
            cursor.execute("""
                SELECT user_id
                FROM subscriptions
                WHERE media_id = ?
            """, (media_id,))
        else:
            cursor.execute("""
                SELECT user_id
                FROM subscriptions
                WHERE media_id = ? AND user_id != ?
            """, (media_id, actor_id))

        users = cursor.fetchall()
        conn.close()

        for (user_id,) in users:
            print(f"🔔 Notification to User {user_id}: {message}")


# Shared notifier instance
notifier = Notifier()
