from typing import Any


class VectorStore:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url

    def similarity_search(self, query: str, k: int = 5) -> list[dict[str, Any]]:
        # TODO: implement actual vector search (pgvector/ES/Chroma)
        return []
