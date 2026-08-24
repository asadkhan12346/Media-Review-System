# models/media.py

class Media:
    def __init__(self, title):
        self.title = title

    def get_type(self):
        raise NotImplementedError("Subclasses must implement get_type")

    def __str__(self):
        return f"{self.get_type().capitalize()} - {self.title}"
