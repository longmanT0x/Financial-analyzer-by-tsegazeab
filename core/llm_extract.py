import os
import json
from openai import OpenAI
from core.schema import Financials


def _get_api_key() -> str:
    """
    Get OpenAI API key from Streamlit secrets or environment variable.
    Raises an error if not found.
    """
    try:
        import streamlit as st
        # Try Streamlit secrets first
        if hasattr(st, 'secrets') and 'openai' in st.secrets and 'api_key' in st.secrets.openai:
            return st.secrets.openai.api_key
    except:
        pass
    
    # Fall back to environment variable
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OpenAI API key not found. Set it in Streamlit secrets (.streamlit/secrets.toml) "
            "or as an environment variable OPENAI_API_KEY"
        )
    return api_key


def _truncate_text(text: str, max_chars: int = 50000, chunk_size: int = 25000) -> str:
    """
    Safely truncate text for LLM processing.
    Takes first chunk + last chunk if text exceeds max_chars.
    
    Args:
        text: The full text to truncate
        max_chars: Maximum characters to keep
        chunk_size: Size of each chunk (first and last)
    
    Returns:
        Truncated text
    """
    if len(text) <= max_chars:
        return text
    
    # Take first chunk and last chunk
    first_chunk = text[:chunk_size]
    last_chunk = text[-chunk_size:]
    
    return f"{first_chunk}\n\n[... middle content truncated ...]\n\n{last_chunk}"


def extract_financials(text: str, model: str = "gpt-4o-mini") -> Financials:
    """
    Extract financial data from PDF text using OpenAI API.
    
    Args:
        text: The extracted text from the PDF
        model: The OpenAI model to use (default: "gpt-4o-mini")
    
    Returns:
        Financials model instance with extracted data
    """
    # Get API key
    api_key = _get_api_key()
    client = OpenAI(api_key=api_key)
    
    # Truncate text if too long
    processed_text = _truncate_text(text)
    
    # Create the prompt for extraction
    prompt = f"""Extract financial data from the following financial statement text.
Return ONLY valid JSON that matches this exact schema:
{{
  "company": string or null,
  "period": string or null,
  "currency": string or null,
  "revenue": number or null,
  "cogs": number or null,
  "operating_income": number or null,
  "net_income": number or null,
  "total_assets": number or null,
  "total_liabilities": number or null,
  "total_equity": number or null,
  "current_assets": number or null,
  "current_liabilities": number or null,
  "cash_and_equivalents": number or null,
  "total_debt": number or null,
  "citations": {{"field_name": "supporting text snippet"}},
  "confidence": {{"field_name": "low|medium|high"}}
}}

Rules:
- Set fields to null if not found or uncertain
- For citations: include a short text snippet (20-100 chars) from the PDF that supports each extracted value
- For confidence: use "low" if uncertain, "medium" if reasonably confident, "high" if very confident
- Only include fields in citations and confidence if you extracted a value (not null)
- Return ONLY the JSON object, no other text

Financial statement text:
{processed_text}
"""
    
    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a financial data extraction assistant. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            response_format={"type": "json_object"}
        )
        
        # Parse the JSON response
        response_text = response.choices[0].message.content
        data = json.loads(response_text)
        
        # Create and return Financials instance
        return Financials(**data)
    
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON response from OpenAI: {str(e)}")
    except Exception as e:
        raise RuntimeError(f"Error calling OpenAI API: {str(e)}")

