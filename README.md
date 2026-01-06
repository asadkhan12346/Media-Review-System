# Media Review System

A command-line application for managing media reviews with user favourites, notifications, and concurrent processing.

## 📋 Features

- **User Management**: Add users with email validation
- **Media Library**: Add movies, songs, webshows with unique titles
- **Review System**: Rate media 1-5 stars with comments
- **Bulk Reviews**: Process multiple reviews concurrently using multithreading
- **Favourites System**: Subscribe to media for personalized notifications
- **Smart Notifications**: Only notify users who favourited the media (excluding reviewers)
- **Caching**: Redis caching for top-rated media (falls back to SQLite)
- **Search**: Find media by title
- **Recommendations**: Get personalized media recommendations

## 🚀 Installation

### Prerequisites
- Python 3.8+
- SQLite (built-in)
- Redis (optional, for caching)

### Setup
1. Clone/download the project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize database:
   ```bash
   python media_review.py
   ```

## 📖 Usage

### Basic Commands

#### Add User
```bash
python media_review.py --add-user "John Doe" "john@example.com"
```

#### Add Media
```bash
python media_review.py --add-media "Inception" movie
python media_review.py --add-media "Shape of You" song
python media_review.py --add-media "Breaking Bad" webshow
```

#### Add Review (Single)
```bash
python media_review.py --review 1 1 5 "Amazing movie!"
```

#### Add Multiple Reviews (Concurrent)
```bash
python media_review.py --review 1 1 5 "Great!" 2 2 4 "Good" 3 3 5 "Awesome"
```

#### Favourite Media (Subscribe for notifications)
```bash
python media_review.py --subscribe 1 1  # User 1 favourites Media 1
```

#### List Favourites
```bash
python media_review.py --favorites 1
```

#### Top Rated Media
```bash
python media_review.py --top-rated  # Uses Redis cache when available
```

#### Search Media
```bash
python media_review.py --search "movie"
```

#### Get Recommendations
```bash
python media_review.py --recommend 1
```

#### List All
```bash
python media_review.py --list-users
python media_review.py --list-media
```

### Help
```bash
python media_review.py --help
```

## 🔧 How It Works

### Architecture
- **CLI Layer**: `media_review.py` - Command parsing and user interaction
- **Services**: `services/` - Business logic (reviews, users, media)
- **Database**: `database/db.py` - SQLite operations
- **Cache**: `cache/redis_cache.py` - Redis caching with SQLite fallback
- **Notifications**: `observer/` - Observer pattern for favourites notifications

### Key Features Explained

#### Multithreaded Bulk Reviews
- Uses `ThreadPoolExecutor` for concurrent processing
- Each review validates independently
- Results returned in input order
- Notifications sent per review

#### Favourites & Notifications
- Subscriptions table tracks user-media favourites
- Notifications only sent to favouriters
- Reviewers excluded from their own notifications

#### Caching Strategy
- Top-rated media cached in Redis (60s TTL)
- Cache invalidated on new reviews
- Graceful fallback to SQLite if Redis unavailable

## 🛠️ Technologies

- **Python 3.8+**
- **SQLite** - Primary database
- **Redis** - Caching (optional)
- **Threading** - Concurrent review processing

## 📁 Project Structure

```
media-review-system/
├── media_review.py          # Main CLI application
├── bulk_reviews_sample.json # Sample data (unused)
├── requirements.txt         # Dependencies
├── README.md               # This file
├── database/
│   └── db.py               # Database setup and connections
├── services/
│   ├── user_service.py     # User operations
│   ├── media_service.py    # Media operations
│   ├── review_service.py   # Review operations & multithreading
│   └── recommendation.py   # Recommendation engine
├── cache/
│   └── redis_cache.py      # Redis caching utilities
├── observer/
│   ├── notifier.py         # Notification system
│   └── observer.py         # Observer pattern base
├── models/
│   ├── media.py            # Media model
│   ├── movie.py            # Movie subclass
│   ├── song.py             # Song subclass
│   └── webshow.py          # Webshow subclass
├── utils/
│   └── threading_utils.py  # Threading utilities
└── factory/
    └── media_factory.py    # Media object factory
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. Feel free to use and modify.


