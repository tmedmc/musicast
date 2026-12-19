class Track:  # TODO make dataclass?
    def __init__(self):
        self.n = int(0)
        self.path = str('')
        self.tags = str('')
        self.playd = int(0)
        self.liked = int(0)

    def set(self, n: int, path: str, tags: str):
        self.n = n
        self.path = path
        self.tags = tags
        self.playd = int(0)
        self.liked = int(0)

    def reset(self):
        self.n = int(0)
        self.path = str('')
        self.tags = str('')
        self.playd = int(0)
        self.liked = int(0)
