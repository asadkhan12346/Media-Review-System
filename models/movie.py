from models.media import Media

class Movie(Media):
    def get_type(self):
        return "movie"
