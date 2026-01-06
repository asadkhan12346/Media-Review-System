from models.media import Media

class Song(Media):
    def get_type(self):
        return "song"
