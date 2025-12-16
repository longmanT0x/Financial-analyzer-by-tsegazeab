#!/usr/bin/env python3
"""
Evaluation script for AI Financial Statement Analyzer.

Reads PDFs from eval/pdfs/, runs extraction, and compares against ground truth.
"""

import os
import sys
import csv
from pathlib import Path
from typing import Dict, Optional, List
import pandas as pd

# Add parent directory to path to import core modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.pdf_extract import pdf_to_text
from core.llm_extract import extract_financials
from core.normalize import detect_scale, apply_scale
from core.schema import Financials


def process_pdf(pdf_path: Path) -> Optional[Financials]:
    """
    Process a single PDF through the extraction pipeline.
    
    Args:
        pdf_path: Path to the PDF file
    
    Returns:
        Financials object with extracted data, or None if error
    """
    try:
        print(f"Processing: {pdf_path.name}...", end=" ", flush=True)
        
        # Read PDF
        with open(pdf_path, 'rb') as f:
            pdf_bytes = f.read()
        
        # Extract text
        extracted_text, pages_extracted = pdf_to_text(pdf_bytes)
        
        if not extracted_text:
            print("❌ No text extracted")
            return None
        
        # Detect scale
        detected_scale = detect_scale(extracted_text)
        
        # Extract financials using AI
        financials = extract_financials(extracted_text)
        
        # Apply scale normalization
        scaled_financials = apply_scale(financials, detected_scale)
        
        print("✅ Done")
        return scaled_financials
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def extract_to_dict(financials: Financials) -> Dict:
    """Convert Financials object to dictionary for CSV."""
    return {
        'company': financials.company,
        'period': financials.period,
        'currency': financials.currency,
        'revenue': financials.revenue,
        'net_income': financials.net_income,
        'total_assets': financials.total_assets,
        'total_liabilities': financials.total_liabilities,
        'total_equity': financials.total_equity,
    }


def calculate_error(extracted: Optional[float], ground_truth: Optional[float]) -> Optional[float]:
    """
    Calculate percent error between extracted and ground truth values.
    
    Returns:
        Percent error, or None if cannot calculate
    """
    if extracted is None or ground_truth is None:
        return None
    
    if ground_truth == 0:
        return None  # Cannot calculate percent error for zero
    
    error = abs(extracted - ground_truth) / abs(ground_truth) * 100
    return error


def main():
    """Main evaluation function."""
    # Setup paths
    eval_dir = Path(__file__).parent
    pdfs_dir = eval_dir / "pdfs"
    results_file = eval_dir / "results.csv"
    ground_truth_file = eval_dir / "ground_truth.csv"
    
    # Check if PDFs directory exists
    if not pdfs_dir.exists():
        print(f"❌ Error: PDFs directory not found at {pdfs_dir}")
        print("   Create eval/pdfs/ and add PDF files to evaluate.")
        return
    
    # Find all PDF files
    pdf_files = list(pdfs_dir.glob("*.pdf"))
    
    if not pdf_files:
        print(f"❌ Error: No PDF files found in {pdfs_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s) to process\n")
    
    # Process each PDF
    results = []
    for pdf_path in sorted(pdf_files):
        financials = process_pdf(pdf_path)
        if financials:
            result = extract_to_dict(financials)
            result['pdf_filename'] = pdf_path.name
            results.append(result)
    
    if not results:
        print("\n❌ No PDFs were successfully processed.")
        return
    
    # Write results to CSV
    df_results = pd.DataFrame(results)
    df_results.to_csv(results_file, index=False)
    print(f"\n✅ Results written to {results_file}")
    
    # Compare with ground truth if available
    if ground_truth_file.exists():
        print(f"\n📊 Comparing against ground truth: {ground_truth_file}")
        
        try:
            df_truth = pd.read_csv(ground_truth_file)
            
            # Merge on pdf_filename (if available) or company
            if 'pdf_filename' in df_truth.columns:
                merged = df_results.merge(df_truth, on='pdf_filename', suffixes=('_extracted', '_truth'))
            else:
                # Fallback: merge on company name
                merged = df_results.merge(df_truth, on='company', suffixes=('_extracted', '_truth'))
            
            if merged.empty:
                print("⚠️  No matching records found between results and ground truth.")
                return
            
            # Calculate errors for numeric fields
            numeric_fields = ['revenue', 'net_income', 'total_assets', 'total_liabilities', 'total_equity']
            
            error_data = []
            for _, row in merged.iterrows():
                error_row = {
                    'company': row.get('company_extracted') or row.get('company_truth', 'Unknown'),
                    'pdf_filename': row.get('pdf_filename', 'N/A')
                }
                
                for field in numeric_fields:
                    extracted_col = f'{field}_extracted'
                    truth_col = f'{field}_truth'
                    
                    if extracted_col in row and truth_col in row:
                        error = calculate_error(
                            row[extracted_col] if pd.notna(row[extracted_col]) else None,
                            row[truth_col] if pd.notna(row[truth_col]) else None
                        )
                        error_row[f'{field}_error_pct'] = error
                
                error_data.append(error_row)
            
            df_errors = pd.DataFrame(error_data)
            
            # Print summary table
            print("\n" + "="*80)
            print("ACCURACY SUMMARY")
            print("="*80)
            
            # Calculate statistics for each field
            summary_rows = []
            for field in numeric_fields:
                error_col = f'{field}_error_pct'
                if error_col in df_errors.columns:
                    errors = df_errors[error_col].dropna()
                    if len(errors) > 0:
                        mean_error = errors.mean()
                        median_error = errors.median()
                        max_error = errors.max()
                        count = len(errors)
                        summary_rows.append({
                            'Field': field.replace('_', ' ').title(),
                            'Count': count,
                            'Mean Error %': f"{mean_error:.2f}",
                            'Median Error %': f"{median_error:.2f}",
                            'Max Error %': f"{max_error:.2f}"
                        })
            
            if summary_rows:
                df_summary = pd.DataFrame(summary_rows)
                print("\n" + df_summary.to_string(index=False))
                
                # Overall accuracy
                all_errors = []
                for field in numeric_fields:
                    error_col = f'{field}_error_pct'
                    if error_col in df_errors.columns:
                        all_errors.extend(df_errors[error_col].dropna().tolist())
                
                if all_errors:
                    overall_mean = sum(all_errors) / len(all_errors)
                    within_1pct = sum(1 for e in all_errors if e <= 1.0)
                    within_5pct = sum(1 for e in all_errors if e <= 5.0)
                    
                    print(f"\n{'='*80}")
                    print(f"Overall Statistics:")
                    print(f"  Total comparisons: {len(all_errors)}")
                    print(f"  Mean error: {overall_mean:.2f}%")
                    print(f"  Within 1% error: {within_1pct}/{len(all_errors)} ({within_1pct/len(all_errors)*100:.1f}%)")
                    print(f"  Within 5% error: {within_5pct}/{len(all_errors)} ({within_5pct/len(all_errors)*100:.1f}%)")
                    print("="*80)
            
            # Save detailed errors
            error_file = eval_dir / "errors.csv"
            df_errors.to_csv(error_file, index=False)
            print(f"\n✅ Detailed errors written to {error_file}")
            
        except Exception as e:
            print(f"❌ Error comparing with ground truth: {str(e)}")
    
    else:
        print(f"\nℹ️  No ground truth file found at {ground_truth_file}")
        print("   Create ground_truth.csv to enable accuracy comparison.")


if __name__ == "__main__":
    main()

