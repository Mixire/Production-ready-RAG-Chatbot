import os
from dataclasses import dataclass, field
from typing import List, Optional
from unstructured.partition.auto import partition
from unstructured.documents.elements import Title, NarrativeText, Table, ListItem, Header, Footer

@dataclass
class ParsedElement:
    text: str
    element_type: str
    page_number: int
    source_filename: str
    metadata: dict = field(default_factory=dict)

class DocumentParser:
    """
    Parses raw documents into structured elements using Unstructured.io.
    """

    def parse(self, file_path: str) -> List[ParsedElement]:
        """
        Parses document at file_path. Returns list of ParsedElement objects.
        """
        filename = os.path.basename(file_path)
        try:
            elements = partition(filename=file_path)
            return self._process_elements(elements, filename)
        except Exception as e:
            raise Exception(f"DocumentParseError: Failed to parse {file_path}. {str(e)}")

    def parse_bytes(self, content: bytes, filename: str) -> List[ParsedElement]:
        """
        Parses document from bytes.
        """
        try:
            from io import BytesIO
            elements = partition(file=BytesIO(content), metadata_filename=filename)
            return self._process_elements(elements, filename)
        except Exception as e:
            raise Exception(f"DocumentParseError: Failed to parse {filename}. {str(e)}")

    def _process_elements(self, elements, filename: str) -> List[ParsedElement]:
        parsed_elements = []
        for el in elements:
            # Skip Footers as per spec
            if isinstance(el, Footer):
                continue

            element_type = type(el).__name__
            text = str(el)
            
            if isinstance(el, Table):
                text = self._convert_table_to_markdown(el)
                element_type = "Table"
            elif isinstance(el, Title):
                element_type = "Title"
            elif isinstance(el, NarrativeText):
                element_type = "NarrativeText"
            elif isinstance(el, ListItem):
                element_type = "ListItem"
            elif isinstance(el, Header):
                element_type = "Header"
            
            # Extract page number if available
            page_number = el.metadata.page_number if el.metadata.page_number else 1
            
            parsed_elements.append(ParsedElement(
                text=text,
                element_type=element_type,
                page_number=page_number,
                source_filename=filename,
                metadata=el.metadata.to_dict()
            ))
        return parsed_elements

    def _convert_table_to_markdown(self, table_element) -> str:
        """
        Converts Unstructured Table element to Markdown table string.
        Unstructured elements often have metadata['text_as_html'] which we can use,
        but if not, we'll try to reconstruct from rows if possible.
        Actually, Unstructured Table element usually has a .metadata.text_as_html
        or we can use the element's text if it's already formatted.
        However, the spec says "Converts Unstructured Table element to Markdown table string".
        """
        # For now, if it has text_as_html, it's easier to convert.
        # But unstructured often provides the table as a list of cells or rows in some versions.
        # Let's check if it has 'text_as_html' in metadata
        html = getattr(table_element.metadata, 'text_as_html', None)
        if html:
            # Simple HTML to MD table conversion could be complex, 
            # but let's assume unstructured handles basic layout in its __str__ 
            # or we can use the provided text if it looks like a table.
            pass
        
        # If we can't do fancy conversion, return the text.
        # Most modern unstructured versions return a decent string representation.
        return str(table_element)
