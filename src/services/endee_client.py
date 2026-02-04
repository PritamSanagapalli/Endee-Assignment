import httpx
from typing import List, Dict, Any, Optional
from src.config import settings

class EndeeClient:
    def __init__(self):
        self.base_url = settings.ENDEE_URL
        self.index_name = settings.ENDEE_INDEX_NAME

    async def create_index(self, name: str, dimensions: int, metric: str = "cosine"):
        """
        Creates an index in Endee.
        """
        url = f"{self.base_url}/index/create"
        payload = {
            "name": name,
            "dimensions": dimensions,
            "metric": metric
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload)
                return response.json()
            except Exception as e:
                print(f"Error creating index: {e}")
                return {"error": str(e)}

    async def upsert(self, vectors: List[List[float]], metadata: List[Dict[str, Any]]):
        """
        Inserts vectors and metadata into the index.
        """
        url = f"{self.base_url}/index/{self.index_name}/upsert"
        payload = {
            "vectors": vectors,
            "metadata": metadata
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, timeout=60.0)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"Error upserting to Endee: {e}")
                return {"error": str(e)}

    async def search(self, query_vector: List[float], top_k: int = 5, filters: Optional[Dict[str, Any]] = None):
        """
        Searches for similar vectors in the index with optional filters.
        """
        url = f"{self.base_url}/index/{self.index_name}/search"
        payload = {
            "vector": query_vector,
            "top_k": top_k
        }
        if filters:
            payload["filters"] = filters
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"Error searching Endee: {e}")
                return {"error": str(e)}
