class Media:
    def __init__(self, media_id, title):
        self.media_id = media_id
        self.title = title

    def get_type(self):
        raise NotImplementedError("Subclasses must implement get_type")

    def __str__(self):
        return f"{self.get_type().capitalize()} - {self.title}"
