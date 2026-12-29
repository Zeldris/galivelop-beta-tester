"""Expected failures."""


class GvbtError(Exception):
    """A failure to tell the person about: `key` is its text key and also its error code."""

    def __init__(self, key: str, **values: object) -> None:
        super().__init__(key)
        self.key = key
        self.values = values
