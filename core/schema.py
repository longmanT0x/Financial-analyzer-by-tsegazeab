from typing import Optional, Dict
from pydantic import BaseModel


class Financials(BaseModel):
    """
    Structured financial data model for storing extracted financial information.
    All numeric fields are optional floats to handle missing or unextracted data.
    """
    
    # Company and period information
    company: Optional[str] = None
    period: Optional[str] = None
    currency: Optional[str] = None
    
    # Income statement fields
    revenue: Optional[float] = None
    cogs: Optional[float] = None  # Cost of Goods Sold
    operating_income: Optional[float] = None
    net_income: Optional[float] = None
    
    # Balance sheet fields
    total_assets: Optional[float] = None
    total_liabilities: Optional[float] = None
    total_equity: Optional[float] = None
    current_assets: Optional[float] = None
    current_liabilities: Optional[float] = None
    cash_and_equivalents: Optional[float] = None
    total_debt: Optional[float] = None
    
    # Metadata fields
    citations: Dict[str, str] = {}  # Maps field names to text snippets that support the extracted value
    confidence: Dict[str, str] = {}  # Maps field names to confidence levels: "low", "medium", or "high"

