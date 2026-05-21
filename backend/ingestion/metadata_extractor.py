from typing import List, Dict
from .parser import ParsedElement

class MetadataExtractor:
    """
    Extracts additional metadata from parsed elements.
    """

    def extract(self, elements: List[ParsedElement]) -> Dict:
        """
        Extracts summary metadata for the document.
        """
        metadata = {
            "total_elements": len(elements),
            "pages": max([el.page_number for el in elements]) if elements else 0,
            "tables_count": len([el for el in elements if el.element_type == "Table"]),
            "doc_type": self._infer_doc_type(elements)
        }
        return metadata

    def _infer_doc_type(self, elements: List[ParsedElement]) -> str:
        # Simple heuristic
        text_blob = " ".join([el.text[:100] for el in elements[:5]]).lower()
        if "safety data sheet" in text_blob or "msds" in text_blob or "sds" in text_blob:
            return "SDS"
        return "Technical Document"
