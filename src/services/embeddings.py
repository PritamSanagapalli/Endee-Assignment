from openai import AsyncOpenAI
import google.generativeai as genai
from sentence_transformers import SentenceTransformer
from src.config import settings
from typing import List

class EmbeddingService:
    def __init__(self):
        self.provider = settings.EMBEDDING_PROVIDER
        self.model_name = settings.EMBEDDING_MODEL
        
        if self.provider == "openai":
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        elif self.provider == "google":
            genai.configure(api_key=settings.GOOGLE_API_KEY)
        elif self.provider == "local":
            self.model = SentenceTransformer(self.model_name)

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generates embeddings for a list of texts.
        """
        if self.provider == "openai":
            response = await self.client.embeddings.create(
                input=texts,
                model=self.model_name
            )
            return [data.embedding for data in response.data]
        
        elif self.provider == "google":
            result = genai.embed_content(
                model=self.model_name,
                content=texts,
                task_type="retrieval_document"
            )
            return result['embedding']
        
        elif self.provider == "local":
            embeddings = self.model.encode(texts)
            return embeddings.tolist()
            
        return []

    async def get_embedding(self, text: str) -> List[float]:
        """
        Generates embedding for a single text.
        """
        if self.provider == "openai":
            embeddings = await self.get_embeddings([text])
            return embeddings[0]
        elif self.provider == "google":
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                task_type="retrieval_query"
            )
            return result['embedding']
        elif self.provider == "local":
            embedding = self.model.encode(text)
            return embedding.tolist()
        return []
