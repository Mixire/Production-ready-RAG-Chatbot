import uuid
from dataclasses import dataclass, field
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .parser import ParsedElement

@dataclass
class DocumentChunk:
    chunk_id: str
    text: str
    source_filename: str
    page_number: int
    element_type: str
    char_start: int
    char_end: int
    metadata: dict = field(default_factory=dict)

class DocumentChunker:
    """
    Splits ParsedElements into retrieval-optimised chunks.
    """

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 64):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False,
        )

    def chunk(self, elements: List[ParsedElement]) -> List[DocumentChunk]:
        """
        Converts list of ParsedElements into list of DocumentChunks.
        """
        chunks = []
        current_context = ""
        
        for i, el in enumerate(elements):
            if el.element_type in ["Title", "Header"]:
                # Update context
                current_context = f"{el.text}\n"
                # Still create a chunk for the header itself?
                # Usually headers are short and don't need separate chunks, 
                # but they help as standalone results.
                # Let's add them.
                chunks.append(self._create_chunk(el, el.text))
                continue
            
            # Combine current element text with context
            combined_text = f"{current_context}{el.text}"
            
            if el.element_type == "Table":
                # Tables are kept as single chunks ALWAYS
                chunks.append(self._create_chunk(el, combined_text))
            else:
                # NarrativeText, ListItem, or others
                if len(combined_text) > self.chunk_size:
                    split_texts = self.text_splitter.split_text(combined_text)
                    for text in split_texts:
                        # If a split chunk doesn't have the context (because it's the 2nd split),
                        # the splitter might have cut it. 
                        # But RecursiveCharacterTextSplitter splits the whole string.
                        chunks.append(self._create_chunk(el, text))
                else:
                    chunks.append(self._create_chunk(el, combined_text))
                
        return chunks

    def _create_chunk(self, el: ParsedElement, text: str) -> DocumentChunk:
        return DocumentChunk(
            chunk_id=str(uuid.uuid4()),
            text=text,
            source_filename=el.source_filename,
            page_number=el.page_number,
            element_type=el.element_type,
            char_start=0, # Simplified
            char_end=len(text),
            metadata=el.metadata
        )
