import re
from core.schema import Financials


def detect_scale(text: str) -> int:
    """
    Detect the scale/unit of financial numbers from text.
    Looks for phrases like "in thousands", "in millions", etc.
    
    Args:
        text: The extracted text from the PDF
    
    Returns:
        Scale multiplier: 1, 1000, or 1_000_000
    """
    if not text:
        return 1
    
    # Convert to lowercase for case-insensitive matching
    text_lower = text.lower()
    
    # Patterns to detect scale indicators
    # Check for millions first (more specific)
    millions_patterns = [
        r'\bin\s+million',
        r'\b\(\$?\s*in\s+million',
        r'amounts?\s+in\s+million',
        r'\(\$?\s*in\s+million',
        r'\$?\s*in\s+million',
        r'\bmillion',
    ]
    
    # Check for thousands
    thousands_patterns = [
        r'\bin\s+thousand',
        r'\b\(\$?\s*in\s+thousand',
        r'amounts?\s+in\s+thousand',
        r'\(\$?\s*in\s+thousand',
        r'\$?\s*in\s+thousand',
        r'\bthousand',
    ]
    
    # Check for millions (higher priority)
    for pattern in millions_patterns:
        if re.search(pattern, text_lower):
            return 1_000_000
    
    # Check for thousands
    for pattern in thousands_patterns:
        if re.search(pattern, text_lower):
            return 1000
    
    # Default: no scaling (assume numbers are already in base units)
    return 1


def apply_scale(financials: Financials, scale: int) -> Financials:
    """
    Apply scale multiplier to all numeric fields in Financials.
    Leaves null values unchanged.
    
    Args:
        financials: The Financials model instance
        scale: The scale multiplier (1, 1000, or 1_000_000)
    
    Returns:
        A new Financials instance with scaled numeric values
    """
    # If scale is 1, no need to scale
    if scale == 1:
        return financials
    
    # Create a dictionary of the current values
    data = financials.model_dump()
    
    # List of numeric fields to scale
    numeric_fields = [
        'revenue',
        'cogs',
        'operating_income',
        'net_income',
        'total_assets',
        'total_liabilities',
        'total_equity',
        'current_assets',
        'current_liabilities',
        'cash_and_equivalents',
        'total_debt'
    ]
    
    # Scale each numeric field if it's not None
    for field in numeric_fields:
        if data[field] is not None:
            data[field] = data[field] * scale
    
    # Create and return a new Financials instance
    return Financials(**data)

