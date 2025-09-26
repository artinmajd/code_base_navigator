from typing import Dict, Iterable, List, Optional

from moorcheh_sdk import ConflictError, MoorchehClient, MoorchehError


class MCNavMoorcheh:
    def __init__(self, api_key: str, namespace: str) -> None:
        self.api_key = api_key
        self.namespace = namespace

    def __enter__(self):
        self.client = MoorchehClient(api_key=self.api_key)
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if hasattr(self, "client"):
                self.client.close()
        finally:
            self.client = None

    # Namespace management
    def ensure_namespace(self, namespace_type: str = "text") -> None:
        try:
            self.client.create_namespace(namespace_name=self.namespace, type=namespace_type)
        except ConflictError:
            pass

    # Ingestion
    def upload_documents(self, documents: List[Dict[str, object]], batch_size: int = 100) -> None:
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            self.client.upload_documents(namespace_name=self.namespace, documents=batch)

    # Search
    def search(self, query: str, top_k: int = 3, threshold: Optional[float] = None) -> Dict[str, object]:
        params: Dict[str, object] = {
            "namespaces": [self.namespace],
            "query": query,
            "top_k": top_k,
        }
        if threshold is not None:
            params["threshold"] = threshold
        return self.client.search(**params)


