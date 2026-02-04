import pypdf
from typing import List, Dict, Any
import io

class PDFService:
    @staticmethod
    def extract_text_and_metadata(pdf_content: bytes) -> Dict[str, Any]:
        """
        Extracts text page by page and basic metadata from a PDF file.
        """
        reader = pypdf.PdfReader(io.BytesIO(pdf_content))
        
        pages_data = []
        full_text = ""
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            pages_data.append({
                "page_number": i + 1,
                "text": text
            })
            full_text += text + "\n"
            
        metadata = reader.metadata
        
        return {
            "title": metadata.get("/Title", "Unknown Title"),
            "author": metadata.get("/Author", "Unknown Author"),
            "pages": pages_data,
            "full_text": full_text
        }

    @staticmethod
    def identify_sections(text: str) -> List[Dict[str, str]]:
        """
        Heuristic to identify sections like Introduction, Methods, etc.
        Handles numbered sections (e.g., "1. INTRODUCTION").
        """
        sections = []
        common_sections = ["ABSTRACT", "INTRODUCTION", "METHODOLOGY", "METHODS", "RESULTS", "DISCUSSION", "CONCLUSION", "REFERENCES"]
        
        lines = text.split('\n')
        current_section = "Unknown"
        current_content = []
        
        for line in lines:
            trimmed_line = line.strip()
            upper_line = trimmed_line.upper()
            
            # Check for header matches (including numbered headers like "1. INTRODUCTION")
            found_header = False
            for section_name in common_sections:
                # Matches "INTRODUCTION", "1 INTRODUCTION", "1. INTRODUCTION", "I. INTRODUCTION"
                import re
                pattern = rf'^(\d+\.?|I+\.?|V?I+\.?|X+\.?)\s*{section_name}$|^{section_name}$'
                if re.match(pattern, upper_line) or upper_line.startswith(f"{section_name} "):
                    if current_content:
                        sections.append({"header": current_section, "content": "\n".join(current_content)})
                    current_section = section_name
                    current_content = []
                    found_header = True
                    break
            
            if not found_header:
                current_content.append(line)
        
        if current_content:
            sections.append({"header": current_section, "content": "\n".join(current_content)})
            
        return sections
