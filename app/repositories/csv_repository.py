from pathlib import Path


class CSVRepository:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
