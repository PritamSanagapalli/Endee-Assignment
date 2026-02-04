from typing import List, Dict, Any
import uuid
from src.processors.pdf_parser import PDFService
from src.processors.chunker import ChunkingService
from src.services.embeddings import EmbeddingService
from src.services.endee_client import EndeeClient
from src.services.llm_service import LLMService
from src.core.citation import CitationManager
from src.config import settings

class RAGEngine:
    def __init__(self):
        self.pdf_service = PDFService()
        self.chunking_service = ChunkingService()
        self.embedding_service = EmbeddingService()
        self.vector_store = EndeeClient()
        self.llm_service = LLMService()

    async def process_and_index_pdf(self, pdf_content: bytes, paper_id: str = None) -> str:
        """
        Full pipeline: Parse PDF -> Chunk -> Embed -> Index
        """
        if not paper_id:
            paper_id = str(uuid.uuid4())

        # 1. Parse PDF
        pdf_data = self.pdf_service.extract_text_and_metadata(pdf_content)
        title = pdf_data.get("title", "Unknown Title")
        author = pdf_data.get("author", "Unknown Author")
        
        # 2. Identify sections for better chunking
        sections = self.pdf_service.identify_sections(pdf_data["full_text"])
        
        # 3. Chunking (using section-aware chunking)
        chunks = self.chunking_service.chunk_by_sections(sections)
        
        # 4. Generate Embeddings
        texts = [chunk["text"] for chunk in chunks]
        embeddings = await self.embedding_service.get_embeddings(texts)
        
        # Determine dimensions from the first embedding
        dimensions = len(embeddings[0]) if embeddings else 768
        
        # 5. Prepare Metadata for Endee
        metadata_list = []
        for i, chunk in enumerate(chunks):
            meta = {
                "paper_id": paper_id,
                "title": title,
                "authors": [author],
                "section": chunk["metadata"].get("section", "Unknown"),
                "chunk_index": i,
                "text": chunk["text"]
            }
            metadata_list.append(meta)
            
        # 6. Index in Endee
        await self.vector_store.create_index(name=settings.ENDEE_INDEX_NAME, dimensions=dimensions)
        await self.vector_store.upsert(vectors=embeddings, metadata=metadata_list)
        
        return paper_id

    async def answer_question(self, question: str, paper_ids: List[str] = None, model_override: str = None) -> Dict[str, Any]:
        """
        Main RAG pipeline: Question -> Vector -> Search -> Build Context -> LLM Answer
        """
        # 1. Convert question to vector
        query_vector = await self.embedding_service.get_embedding(question)
        
        # 2. Search Endee with optional filters
        filters = None
        if paper_ids:
            filters = {"paper_id": {"$in": paper_ids}}
            
        search_results = await self.vector_store.search(query_vector, top_k=5, filters=filters)
        
        # 3. Extract relevant chunks from search results
        relevant_chunks = []
        for result in search_results.get("results", []):
            relevant_chunks.append({
                "text": result["metadata"].get("text", ""),
                "metadata": result["metadata"]
            })
            
        # 4. Get answer from LLM
        answer = await self.llm_service.get_answer(question, relevant_chunks, model_override=model_override)
        
        # 5. Format citations
        unique_sources = CitationManager.get_unique_sources([c["metadata"] for c in relevant_chunks])
        citations = [CitationManager.format_citation(meta) for meta in unique_sources]
        
        return {
            "answer": answer,
            "citations": citations,
            "sources": relevant_chunks
        }
