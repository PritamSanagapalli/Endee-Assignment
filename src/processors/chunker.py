from typing import List, Dict, Any
import re

class ChunkingService:
    @staticmethod
    def chunk_paper(pages: List[Dict[str, Any]], chunk_size: int = 800, overlap: int = 200) -> List[Dict[str, Any]]:
        """
        Splits paper text into chunks of ~800 words with 200 words overlap.
        Preserves page numbers.
        """
        chunks = []
        words_with_metadata = []
        for page in pages:
            page_num = page["page_number"]
            words = page["text"].split()
            for word in words:
                words_with_metadata.append({"word": word, "page": page_num})
        
        i = 0
        while i < len(words_with_metadata):
            chunk_data = words_with_metadata[i : i + chunk_size]
            if not chunk_data: break
                
            chunk_text = " ".join([d["word"] for d in chunk_data])
            start_page = chunk_data[0]["page"]
            end_page = chunk_data[-1]["page"]
            
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "start_page": start_page,
                    "end_page": end_page,
                    "chunk_index": len(chunks)
                }
            })
            i += (chunk_size - overlap)
            if overlap >= chunk_size: i += chunk_size
                
        return chunks

    @staticmethod
    def chunk_by_sections(sections: List[Dict[str, str]], chunk_size: int = 800, overlap: int = 200) -> List[Dict[str, Any]]:
        """
        Sentence-aware chunking that respects section headers.
        1. Split section content into sentences.
        2. Group sentences into chunks of ~chunk_size words.
        3. Maintain overlap.
        """
        chunks = []
        
        for section in sections:
            header = section["header"]
            content = section["content"]
            
            # Simple sentence splitting heuristic
            sentences = re.split(r'(?<=[.!?])\s+', content)
            
            current_chunk_sentences = []
            current_word_count = 0
            
            for sentence in sentences:
                sentence_word_count = len(sentence.split())
                
                if current_word_count + sentence_word_count > chunk_size and current_chunk_sentences:
                    # Finalize current chunk
                    chunk_text = f"[{header}]\n" + " ".join(current_chunk_sentences)
                    chunks.append({
                        "text": chunk_text,
                        "metadata": {
                            "section": header,
                            "chunk_index": len(chunks)
                        }
                    })
                    
                    # Handle overlap: keep last few sentences for overlap
                    overlap_sentences = []
                    overlap_count = 0
                    for s in reversed(current_chunk_sentences):
                        s_count = len(s.split())
                        if overlap_count + s_count <= overlap:
                            overlap_sentences.insert(0, s)
                            overlap_count += s_count
                        else:
                            break
                    
                    current_chunk_sentences = overlap_sentences
                    current_word_count = overlap_count
                
                current_chunk_sentences.append(sentence)
                current_word_count += sentence_word_count
                
            # Final chunk for the section
            if current_chunk_sentences:
                chunk_text = f"[{header}]\n" + " ".join(current_chunk_sentences)
                chunks.append({
                    "text": chunk_text,
                    "metadata": {
                        "section": header,
                        "chunk_index": len(chunks)
                    }
                })
                    
        return chunks
