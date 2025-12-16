import fitz  # PyMuPDF

def pdf_to_text(pdf_bytes: bytes, max_pages: int = 60) -> tuple[str, int]:
    """
    Extract text from a PDF file.
    
    Args:
        pdf_bytes: The PDF file content as bytes
        max_pages: Maximum number of pages to extract (default: 60)
    
    Returns:
        A tuple containing (extracted_text, pages_extracted)
    """
    # Open the PDF from bytes
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    # Extract text from pages (up to max_pages)
    pages_extracted = min(len(doc), max_pages)
    text_parts = []
    
    for page_num in range(pages_extracted):
        page = doc[page_num]
        text_parts.append(page.get_text())
    
    # Close the document
    doc.close()
    
    # Combine all text parts
    extracted_text = "\n".join(text_parts)
    
    return extracted_text, pages_extracted

