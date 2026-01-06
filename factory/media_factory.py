from models.movie import Movie
from models.webshow import WebShow
from models.song import Song

class MediaFactory:
    @staticmethod
    def create(title, media_type):
        if media_type == "movie":
            return Movie(title)
        if media_type == "webshow":
            return WebShow(title)
        if media_type == "song":
            return Song(title)
        raise ValueError("Invalid media type")
