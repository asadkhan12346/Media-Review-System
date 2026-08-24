from observer.notifier import notifier
import argparse, sys, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from database.db import create_tables
from services.user_service import add_user, list_users, list_favorites
from services.media_service import add_media, list_media, search_media
from services.review_service import add_review
from services.recommendation import get_top_rated, recommend_for_user

create_tables()

parser = argparse.ArgumentParser(description="Media Review System")

parser.add_argument("--add-user", nargs=2, metavar=("name", "email"))
parser.add_argument("--list-users", action="store_true")

parser.add_argument("--add-media", nargs=2, metavar=("title", "type"))
parser.add_argument("--list-media", action="store_true")
parser.add_argument("--search", metavar="title")

parser.add_argument("--review", nargs=3, metavar=("user_id", "media_id", "rating"))
parser.add_argument("--top-rated", action="store_true")
parser.add_argument("--recommend", metavar="user_id")
parser.add_argument("--favorites", metavar="user_id")

args = parser.parse_args()

# ADD USER
if args.add_user:
    name, email = args.add_user
    success, result = add_user(name, email)

    if success:
        print(f"✅ User added successfully (ID: {result})")
    else:
        print(f"⚠️ User already exists (ID: {result})")

# LIST USERS
elif args.list_users:
    for u in list_users():
        print(f"{u[0]} | {u[1]} | {u[2]}")

# ADD MEDIA
elif args.add_media:
    title, media_type = args.add_media
    success, result = add_media(title, media_type)

    if success:
        print(f"✅ Media added successfully (ID: {result})")
    else:
        print(f"⚠️ Media already exists (ID: {result})")

# LIST MEDIA
elif args.list_media:
    for m in list_media():
        print(m)

# SEARCH MEDIA
elif args.search:
    results = search_media(args.search)
    if not results:
        print("❌ No matching media found")
    for m in results:
        print(m)

# ADD REVIEW
elif args.review:
    user_id, media_id, rating = map(int, args.review)
    success, msg = add_review(user_id, media_id, rating)
    print(msg)

# TOP RATED
elif args.top_rated:
    for m in get_top_rated():
        print(m)

# RECOMMEND
elif args.recommend:
    for m in recommend_for_user(int(args.recommend)):
        print(m)

# FAVORITES
elif args.favorites:
    for f in list_favorites(int(args.favorites)):
        print(f)

else:
    print("❌ No valid command")
