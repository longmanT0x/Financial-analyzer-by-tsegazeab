from typing import List
from core.schema import Financials


def validate_financials(financials: Financials) -> List[str]:
    """
    Generate validation warnings from Financials data and computed ratios.
    
    Args:
        financials: The Financials model instance with extracted data
    
    Returns:
        A list of warning messages (empty if no warnings)
    """
    warnings = []
    
    # Check 1: Balance sheet identity (Assets ≈ Liabilities + Equity within 2% tolerance)
    if (financials.total_assets is not None and 
        financials.total_liabilities is not None and 
        financials.total_equity is not None):
        
        liabilities_plus_equity = financials.total_liabilities + financials.total_equity
        difference = abs(financials.total_assets - liabilities_plus_equity)
        tolerance = financials.total_assets * 0.02  # 2% tolerance
        
        if difference > tolerance:
            percentage_diff = (difference / financials.total_assets) * 100
            warnings.append(
                f"⚠️ Balance sheet identity check failed: Assets ({financials.total_assets:,.0f}) "
                f"does not equal Liabilities + Equity ({liabilities_plus_equity:,.0f}). "
                f"Difference: {percentage_diff:.2f}% (tolerance: 2%)"
            )
    
    # Check 2: Net margin outside [-1, +1] range
    if financials.revenue is not None and financials.revenue != 0:
        if financials.net_income is not None:
            net_margin = financials.net_income / financials.revenue
            if net_margin < -1 or net_margin > 1:
                warnings.append(
                    f"⚠️ Net margin is outside normal range [-1, +1]: {net_margin:.2%}. "
                    f"This may indicate data quality issues."
                )
    
    # Check 3: Current ratio extremely low (<0.8) or extremely high (>5)
    if (financials.current_assets is not None and 
        financials.current_liabilities is not None and 
        financials.current_liabilities != 0):
        
        current_ratio = financials.current_assets / financials.current_liabilities
        if current_ratio < 0.8:
            warnings.append(
                f"⚠️ Current ratio is very low ({current_ratio:.2f} < 0.8). "
                f"This may indicate liquidity concerns and needs investigation."
            )
        elif current_ratio > 5:
            warnings.append(
                f"⚠️ Current ratio is very high ({current_ratio:.2f} > 5). "
                f"This may indicate inefficient use of assets and needs investigation."
            )
    
    # Check 4: Warn if most fields are null (likely extraction failure)
    # Count non-null numeric fields (excluding citations and confidence)
    numeric_fields = [
        financials.revenue,
        financials.cogs,
        financials.operating_income,
        financials.net_income,
        financials.total_assets,
        financials.total_liabilities,
        financials.total_equity,
        financials.current_assets,
        financials.current_liabilities,
        financials.cash_and_equivalents,
        financials.total_debt
    ]
    
    non_null_count = sum(1 for field in numeric_fields if field is not None)
    total_fields = len(numeric_fields)
    
    # Warn if less than 30% of numeric fields are populated
    if non_null_count < (total_fields * 0.3):
        warnings.append(
            f"⚠️ Most financial fields are null ({non_null_count}/{total_fields} populated). "
            f"This may indicate extraction failure. Please verify the PDF contains financial statements."
        )
    
    return warnings

