from typing import List, Dict, Optional
from core.schema import Financials


def _safe_divide(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    """
    Safely divide two numbers, handling None and zero cases.
    
    Args:
        numerator: The numerator value (can be None)
        denominator: The denominator value (can be None)
    
    Returns:
        The division result, or None if division is not possible
    """
    if numerator is None or denominator is None:
        return None
    if denominator == 0:
        return None
    return numerator / denominator


def compute_ratios(financials: Financials) -> List[Dict[str, str]]:
    """
    Compute key financial ratios from extracted financial data.
    
    Args:
        financials: The Financials model instance with extracted data
    
    Returns:
        A list of dictionaries, each containing:
        - "Ratio": Name of the ratio
        - "Value": The computed value as a formatted string, or "N/A" if cannot be computed
        - "Formula": The formula used to calculate the ratio
    """
    ratios = []
    
    # Gross Margin = (Revenue - COGS) / Revenue
    gross_profit = None
    if financials.revenue is not None and financials.cogs is not None:
        gross_profit = financials.revenue - financials.cogs
    gross_margin = _safe_divide(gross_profit, financials.revenue)
    ratios.append({
        "Ratio": "Gross Margin",
        "Value": f"{gross_margin:.2%}" if gross_margin is not None else "N/A",
        "Formula": "(Revenue - COGS) / Revenue"
    })
    
    # Operating Margin = Operating Income / Revenue
    operating_margin = _safe_divide(financials.operating_income, financials.revenue)
    ratios.append({
        "Ratio": "Operating Margin",
        "Value": f"{operating_margin:.2%}" if operating_margin is not None else "N/A",
        "Formula": "Operating Income / Revenue"
    })
    
    # Net Margin = Net Income / Revenue
    net_margin = _safe_divide(financials.net_income, financials.revenue)
    ratios.append({
        "Ratio": "Net Margin",
        "Value": f"{net_margin:.2%}" if net_margin is not None else "N/A",
        "Formula": "Net Income / Revenue"
    })
    
    # Current Ratio = Current Assets / Current Liabilities
    current_ratio = _safe_divide(financials.current_assets, financials.current_liabilities)
    ratios.append({
        "Ratio": "Current Ratio",
        "Value": f"{current_ratio:.2f}" if current_ratio is not None else "N/A",
        "Formula": "Current Assets / Current Liabilities"
    })
    
    # Debt-to-Equity = Total Debt / Total Equity
    debt_to_equity = _safe_divide(financials.total_debt, financials.total_equity)
    ratios.append({
        "Ratio": "Debt-to-Equity",
        "Value": f"{debt_to_equity:.2f}" if debt_to_equity is not None else "N/A",
        "Formula": "Total Debt / Total Equity"
    })
    
    # ROA (Return on Assets) = Net Income / Total Assets
    roa = _safe_divide(financials.net_income, financials.total_assets)
    ratios.append({
        "Ratio": "ROA",
        "Value": f"{roa:.2%}" if roa is not None else "N/A",
        "Formula": "Net Income / Total Assets"
    })
    
    # ROE (Return on Equity) = Net Income / Total Equity
    roe = _safe_divide(financials.net_income, financials.total_equity)
    ratios.append({
        "Ratio": "ROE",
        "Value": f"{roe:.2%}" if roe is not None else "N/A",
        "Formula": "Net Income / Total Equity"
    })
    
    return ratios

