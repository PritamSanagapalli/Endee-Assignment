from typing import List, Dict, Any

class CitationManager:
    @staticmethod
    def format_citation(metadata: Dict[str, Any]) -> str:
        """
        Formats a citation string from metadata.
        Example: [Introduction, Page 2]
        """
        section = metadata.get("section", "Unknown Section")
        page = metadata.get("start_page", metadata.get("page", "N/A"))
        return f"[{section}, Page {page}]"

    @staticmethod
    def get_unique_sources(sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Returns a list of unique sources based on paper_id and section.
        """
        seen = set()
        unique_sources = []
        for source in sources:
            key = (source.get("paper_id"), source.get("section"))
            if key not in seen:
                seen.add(key)
                unique_sources.append(source)
        return unique_sources
