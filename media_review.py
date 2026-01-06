from observer.notifier import notifier
import argparse, sys, os
import ast

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from database.db import create_tables
from cache.redis_cache import get_cache, set_cache
from services.user_service import add_user, list_users, list_favorites
from services.media_service import add_media, list_media, search_media
from services.review_service import add_review, add_reviews_concurrent
from services.recommendation import get_top_rated, recommend_for_user


# ---------------- INITIAL SETUP ---------------- #

# Ensure database tables exist
create_tables()

parser = argparse.ArgumentParser(description="Media Review System")


# ---------------- USER COMMANDS ---------------- #

parser.add_argument("--add-user", nargs=2, metavar=("name", "email"))
parser.add_argument("--list-users", action="store_true")


# ---------------- MEDIA COMMANDS ---------------- #

parser.add_argument("--add-media", nargs=2, metavar=("title", "type"))
parser.add_argument("--list", action="store_true")          # alias
parser.add_argument("--list-media", action="store_true")
parser.add_argument("--search", metavar="title")


# ---------------- REVIEW COMMAND ---------------- #

parser.add_argument(
    "--review",
    nargs='+',
    metavar=("user_id media_id rating comment ...")
)


# ---------------- OTHER COMMANDS ---------------- #

parser.add_argument("--top-rated", action="store_true")
parser.add_argument("--recommend", metavar="user_id")
parser.add_argument("--subscribe", nargs=2, metavar=("user_id", "media_id"))
parser.add_argument("--favorites", metavar="user_id")

args = parser.parse_args()


# ---------------- COMMAND HANDLING ---------------- #

# ADD USER
if args.add_user:
    name, email = args.add_user
    created, user_id = add_user(name, email)

    if created:
        print("✅ User added successfully")
        print(f"🆔 User ID: {user_id}")
    else:
        print("❌ Email already exists")
        print(f"🆔 Existing User ID: {user_id}")


# LIST USERS
elif args.list_users:
    users = list_users()
    if not users:
        print("⚠️ No users found")
    for u in users:
        print(f"{u[0]} | {u[1]} | {u[2]}")


# ADD MEDIA
elif args.add_media:
    title, media_type = args.add_media
    add_media(title, media_type)
    print("✅ Media added")


# LIST MEDIA
elif args.list or args.list_media:
    media = list_media()
    if not media:
        print("⚠️ No media found")
    for m in media:
        print(m)


# SEARCH MEDIA
elif args.search:
    results = search_media(args.search)
    if not results:
        print("❌ No matching media found")
    for m in results:
        print(m)


# ADD REVIEW(S) (user_id, media_id, rating, comment) - supports multiple reviews concurrently
elif args.review:
    parts = args.review
    if len(parts) % 4 != 0:
        print("❌ --review requires groups of 4 arguments: user_id media_id rating comment")
        sys.exit(1)

    if len(parts) == 4:
        # Single review
        user_id, media_id, rating, comment = parts
        success, msg = add_review(
            int(user_id),
            int(media_id),
            int(rating),
            comment
        )
        print(msg)
    else:
        # Multiple reviews - process concurrently
        reviews = []
        for i in range(0, len(parts), 4):
            u = parts[i]
            m = parts[i+1]
            r = parts[i+2]
            c = parts[i+3]
            reviews.append({"user_id": int(u), "media_id": int(m), "rating": int(r), "comment": c})

        results = add_reviews_concurrent(reviews)
        for ok, message in results:
            print(message)


# TOP RATED MEDIA
elif args.top_rated:
    key = "top_rated_media"
    cached = get_cache(key)

    if cached:
        try:
            results = ast.literal_eval(cached)
            print("⚡ From Redis")
        except Exception:
            results = get_top_rated()
            set_cache(key, repr(results))
            print("🗄️ From SQLite")
    else:
        results = get_top_rated()
        set_cache(key, repr(results))
        print("🗄️ From SQLite")

    if not results:
        print("⚠️ No reviews available")
    for _, title, media_type, avg in results:
        print(f"{title} ({media_type}) | ⭐ Avg Rating: {avg:.2f}")


# RECOMMENDATION
elif args.recommend:
    recommendations = recommend_for_user(int(args.recommend))
    if not recommendations:
        print("⚠️ No recommendations available")
    for r in recommendations:
        print(r)


# SUBSCRIBE TO MEDIA
elif args.subscribe:
    user_id, media_id = args.subscribe
    added = notifier.subscribe(int(user_id), int(media_id))

    if added:
        print("✅ Subscription added")
    else:
        print("⚠️ Already subscribed to this media")


# LIST FAVOURITES / SUBSCRIPTIONS
elif args.favorites:
    favs = list_favorites(int(args.favorites))
    if not favs:
        print("⚠️ No favourites found for this user")
    for mid, title, mtype in favs:
        print(f"{mid} | {title} | {mtype}")


# INVALID COMMAND
else:
    print("❌ No valid command")
