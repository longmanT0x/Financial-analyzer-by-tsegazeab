import streamlit as st
import json
import csv
import io
import pandas as pd
from datetime import datetime
from core.pdf_extract import pdf_to_text
from core.schema import Financials
from core.llm_extract import extract_financials
from core.ratios import compute_ratios
from core.validation import validate_financials
from core.normalize import detect_scale, apply_scale

# Page configuration
st.set_page_config(
    page_title="AI Financial Statement Analyzer",
    page_icon="📊",
    layout="wide"
)

# Load custom CSS
def load_css():
    """Load custom CSS from assets/style.css"""
    try:
        with open("assets/style.css", "r") as f:
            css = f.read()
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        # Fallback to inline CSS if file not found
        st.markdown("""
            <style>
            .main-header {
                padding: 2rem 0 1rem 0;
                border-bottom: 2px solid #e0e0e0;
                margin-bottom: 2rem;
            }
            .tagline {
                color: #666;
                font-size: 1.1rem;
                margin-top: 0.5rem;
            }
            .footer {
                margin-top: 4rem;
                padding-top: 2rem;
                border-top: 1px solid #e0e0e0;
                text-align: center;
                color: #888;
                font-size: 0.9rem;
            }
            </style>
        """, unsafe_allow_html=True)

load_css()

# Header
st.markdown("""
    <div class="main-header">
        <h1>AI Financial Statement Analyzer</h1>
        <p class="tagline">Extract, validate, and analyze financial data from PDF statements</p>
    </div>
""", unsafe_allow_html=True)

# Initialize session state
if "extracted_financials" not in st.session_state:
    st.session_state.extracted_financials = None
if "detected_scale" not in st.session_state:
    st.session_state.detected_scale = 1
if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = ""
if "pages_extracted" not in st.session_state:
    st.session_state.pages_extracted = 0

# Sidebar Settings
with st.sidebar:
    st.header("Settings")
    
    # Model Selection
    model_options = ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"]
    selected_model = st.selectbox(
        "AI Model",
        options=model_options,
        index=0,
        help="Select the OpenAI model for extraction"
    )
    
    # Max Pages
    max_pages = st.slider(
        "Max Pages to Extract",
        min_value=10,
        max_value=100,
        value=60,
        step=10,
        help="Maximum number of pages to extract from PDF"
    )
    
    st.divider()
    
    # Display Options
    st.subheader("Display Options")
    show_evidence = st.toggle(
        "Show Evidence",
        value=True,
        help="Display confidence levels and citations"
    )
    show_raw_output = st.toggle(
        "Show Raw Output",
        value=False,
        help="Display raw JSON data"
    )

# Two-column layout
left_col, right_col = st.columns([1, 1.5], gap="large")

# LEFT COLUMN: Upload, Actions
with left_col:
    with st.container():
        st.header("Upload")
        
        # PDF Upload
        uploaded_file = st.file_uploader(
            "Upload PDF Financial Statement",
            type=["pdf"],
            help="Upload a financial statement PDF file (10-K, 10-Q, annual report, etc.)"
        )
        
        # Clear results if new file uploaded
        if uploaded_file is not None:
            # Check if this is a new file
            if "last_uploaded_file" not in st.session_state or st.session_state.last_uploaded_file != uploaded_file.name:
                st.session_state.extracted_financials = None
                st.session_state.last_uploaded_file = uploaded_file.name
        
        # File info display
        if uploaded_file is not None:
            st.info(f"**File:** {uploaded_file.name}  \n**Size:** {uploaded_file.size / 1024:.2f} KB")
            
            # Extract text from PDF
            try:
                pdf_bytes = uploaded_file.read()
                extracted_text, pages_extracted = pdf_to_text(pdf_bytes, max_pages=max_pages)
                detected_scale = detect_scale(extracted_text)
                
                # Store in session state
                st.session_state.extracted_text = extracted_text
                st.session_state.pages_extracted = pages_extracted
                st.session_state.detected_scale = detected_scale
                
                # Display extraction status
                scale_labels = {
                    1: "Base units",
                    1000: "Thousands (×1K)",
                    1_000_000: "Millions (×1M)"
                }
                st.success(f"Text extracted: {pages_extracted} pages, {len(extracted_text):,} characters  \nScale detected: {scale_labels.get(detected_scale, 'Unknown')}")
                
            except Exception as e:
                st.error(f"Error extracting text: {str(e)}")
                st.session_state.extracted_text = ""
        
        st.divider()
        
        # Actions section
        st.header("Actions")
        
        if st.session_state.extracted_text:
            if st.button("Run AI Extraction", type="primary", use_container_width=True):
                with st.spinner("Extracting financial data..."):
                    try:
                        financials = extract_financials(st.session_state.extracted_text, model=selected_model)
                        scaled_financials = apply_scale(financials, st.session_state.detected_scale)
                        st.session_state.extracted_financials = scaled_financials
                        st.rerun()
                    except ValueError as e:
                        st.error(f"Configuration Error: {str(e)}")
                    except Exception as e:
                        st.error(f"Extraction Error: {str(e)}")
        else:
            st.info("Upload a PDF to begin extraction")
        
        # Preview text expander
        if st.session_state.extracted_text:
            with st.expander("Preview Extracted Text"):
                preview_text = st.session_state.extracted_text[:1000]
                st.text(preview_text)
                if len(st.session_state.extracted_text) > 1000:
                    st.caption(f"Showing first 1,000 of {len(st.session_state.extracted_text):,} characters")

# RIGHT COLUMN: Outputs
with right_col:
    if st.session_state.extracted_financials is not None:
        financials = st.session_state.extracted_financials
        warnings = validate_financials(financials)
        
        # Count filled fields
        all_fields = [
            financials.company, financials.period, financials.currency,
            financials.revenue, financials.cogs, financials.operating_income,
            financials.net_income, financials.total_assets, financials.total_liabilities,
            financials.total_equity, financials.current_assets, financials.current_liabilities,
            financials.cash_and_equivalents, financials.total_debt
        ]
        filled_count = sum(1 for field in all_fields if field is not None)
        
        # Run Summary
        with st.container():
            st.header("Run Summary")
            summary_cols = st.columns(5)
            with summary_cols[0]:
                st.metric("Company", financials.company or "N/A")
            with summary_cols[1]:
                st.metric("Period", financials.period or "N/A")
            with summary_cols[2]:
                st.metric("Currency", financials.currency or "N/A")
            with summary_cols[3]:
                scale_labels = {
                    1: "Base units",
                    1000: "Thousands",
                    1_000_000: "Millions"
                }
                st.metric("Scale", scale_labels.get(st.session_state.detected_scale, "Unknown"))
            with summary_cols[4]:
                st.metric("Fields", f"{filled_count}/14")
                st.metric("Warnings", len(warnings))
        
        st.divider()
        
        # Prominent Warnings Callout
        if warnings:
            with st.container():
                # Clean up warning messages (remove emoji if present)
                cleaned_warnings = [w.replace("⚠️", "").strip() for w in warnings]
                
                if len(warnings) == 1:
                    st.warning(f"**Validation Issue Detected:** {cleaned_warnings[0]}")
                else:
                    st.error(f"**{len(warnings)} Validation Issues Detected:**")
                    for warning in cleaned_warnings:
                        st.write(f"• {warning}")
        else:
            with st.container():
                st.success("**Validation Status:** All checks passed. No issues detected.")
        
        st.divider()
        
        # Compute ratios once for use in Executive Summary and Financial Ratios section
        ratios = compute_ratios(financials)
        current_ratio_value = None
        roe_value = None
        for ratio in ratios:
            if ratio["Ratio"] == "Current Ratio":
                current_ratio_value = ratio["Value"]
            elif ratio["Ratio"] == "ROE":
                roe_value = ratio["Value"]
        
        # Executive Summary
        with st.container():
            st.header("Executive Summary")
            
            # Helper function to format numbers
            def format_currency(value):
                if value is None:
                    return "N/A"
                if abs(value) >= 1_000_000_000:
                    return f"${value/1_000_000_000:.2f}B"
                elif abs(value) >= 1_000_000:
                    return f"${value/1_000_000:.2f}M"
                elif abs(value) >= 1_000:
                    return f"${value/1_000:.2f}K"
                else:
                    return f"${value:,.2f}"
            
            # Key metrics in 3x2 grid
            metric_cols1 = st.columns(3)
            metric_cols2 = st.columns(3)
            
            with metric_cols1[0]:
                st.metric("Revenue", format_currency(financials.revenue))
            with metric_cols1[1]:
                st.metric("Net Income", format_currency(financials.net_income))
            with metric_cols1[2]:
                st.metric("Total Assets", format_currency(financials.total_assets))
            
            with metric_cols2[0]:
                st.metric("Total Debt", format_currency(financials.total_debt))
            with metric_cols2[1]:
                st.metric("Current Ratio", current_ratio_value or "N/A")
            with metric_cols2[2]:
                st.metric("ROE", roe_value or "N/A")
            
            # Scale and fields info
            info_cols = st.columns(2)
            with info_cols[0]:
                scale_labels = {
                    1: "Base units",
                    1000: "Thousands (×1K)",
                    1_000_000: "Millions (×1M)"
                }
                st.caption(f"**Scale:** {scale_labels.get(st.session_state.detected_scale, 'Unknown')}")
            with info_cols[1]:
                st.caption(f"**Fields Extracted:** {filled_count}/14")
            
            if st.session_state.detected_scale != 1:
                scale_labels_detail = {
                    1000: "thousands (×1,000)",
                    1_000_000: "millions (×1,000,000)"
                }
                st.caption(f"Values normalized from {scale_labels_detail.get(st.session_state.detected_scale, 'detected scale')} to base units.")
        
        st.divider()
        
        # Verdict Section
        with st.container():
            st.header("Verdict")
            
            # Analyze financials to generate verdict
            strengths = []
            weaknesses = []
            red_flags = []
            
            # Analyze ratios and metrics
            for ratio in ratios:
                ratio_name = ratio["Ratio"]
                ratio_value = ratio["Value"]
                
                if ratio_value == "N/A":
                    continue
                
                # Current Ratio analysis
                if ratio_name == "Current Ratio":
                    try:
                        cr_value = float(ratio_value)
                        if cr_value >= 2.0:
                            strengths.append(f"Strong liquidity position (Current Ratio: {ratio_value})")
                        elif cr_value >= 1.0:
                            strengths.append(f"Adequate liquidity (Current Ratio: {ratio_value})")
                        elif cr_value < 0.8:
                            red_flags.append(f"Low liquidity - potential cash flow concerns (Current Ratio: {ratio_value})")
                        elif cr_value > 5.0:
                            weaknesses.append(f"Excess liquidity - may indicate inefficient asset use (Current Ratio: {ratio_value})")
                    except:
                        pass
                
                # ROE analysis
                elif ratio_name == "ROE":
                    try:
                        roe_pct = float(ratio_value.replace("%", ""))
                        if roe_pct >= 15:
                            strengths.append(f"Strong return on equity (ROE: {ratio_value})")
                        elif roe_pct >= 10:
                            strengths.append(f"Good return on equity (ROE: {ratio_value})")
                        elif roe_pct < 5:
                            weaknesses.append(f"Low return on equity (ROE: {ratio_value})")
                        elif roe_pct < 0:
                            red_flags.append(f"Negative return on equity - equity erosion (ROE: {ratio_value})")
                    except:
                        pass
                
                # Net Margin analysis
                elif ratio_name == "Net Margin":
                    try:
                        margin_pct = float(ratio_value.replace("%", ""))
                        if margin_pct >= 10:
                            strengths.append(f"Strong profitability (Net Margin: {ratio_value})")
                        elif margin_pct >= 5:
                            strengths.append(f"Healthy profitability (Net Margin: {ratio_value})")
                        elif margin_pct < 0:
                            red_flags.append(f"Negative net margin - operating at a loss (Net Margin: {ratio_value})")
                        elif margin_pct < 2:
                            weaknesses.append(f"Thin profit margins (Net Margin: {ratio_value})")
                    except:
                        pass
                
                # Debt-to-Equity analysis
                elif ratio_name == "Debt-to-Equity":
                    try:
                        dte_value = float(ratio_value)
                        if dte_value <= 0.5:
                            strengths.append(f"Conservative debt levels (Debt-to-Equity: {ratio_value})")
                        elif dte_value <= 1.0:
                            strengths.append(f"Moderate debt levels (Debt-to-Equity: {ratio_value})")
                        elif dte_value > 2.0:
                            red_flags.append(f"High debt burden - elevated financial risk (Debt-to-Equity: {ratio_value})")
                        elif dte_value > 1.5:
                            weaknesses.append(f"Elevated debt levels (Debt-to-Equity: {ratio_value})")
                    except:
                        pass
            
            # Check for positive net income
            if financials.net_income is not None and financials.net_income > 0:
                strengths.append(f"Profitable operations (Net Income: ${financials.net_income:,.0f})")
            elif financials.net_income is not None and financials.net_income < 0:
                red_flags.append(f"Operating at a loss (Net Income: ${financials.net_income:,.0f})")
            
            # Check extraction completeness
            if filled_count >= 12:
                strengths.append(f"Comprehensive data extraction ({filled_count}/14 fields)")
            elif filled_count < 8:
                weaknesses.append(f"Incomplete data extraction ({filled_count}/14 fields) - some analysis limited")
            
            # Check balance sheet identity
            balance_sheet_issue = any("Balance sheet identity" in w for w in warnings)
            if balance_sheet_issue:
                red_flags.append("Balance sheet identity mismatch - data quality concerns")
            
            # Display verdict
            verdict_cols = st.columns(3)
            
            with verdict_cols[0]:
                st.subheader("Strengths")
                if strengths:
                    for item in strengths:
                        st.write(f"• {item}")
                else:
                    st.caption("No notable strengths identified")
            
            with verdict_cols[1]:
                st.subheader("Weaknesses")
                if weaknesses:
                    for item in weaknesses:
                        st.write(f"• {item}")
                else:
                    st.caption("No significant weaknesses identified")
            
            with verdict_cols[2]:
                st.subheader("Red Flags")
                if red_flags:
                    for item in red_flags:
                        st.write(f"• {item}")
                else:
                    st.caption("No red flags identified")
        
        st.divider()
        
        # Confidence & Evidence (conditional)
        if show_evidence:
            with st.container():
                st.header("Confidence & Evidence")
                with st.expander("View Details"):
                    if financials.confidence:
                        st.subheader("Confidence Levels")
                        confidence_data = [
                            {"Field": field, "Confidence": confidence.upper()}
                            for field, confidence in financials.confidence.items()
                        ]
                        st.dataframe(confidence_data, use_container_width=True, hide_index=True)
                    
                    if financials.citations:
                        st.subheader("Evidence Citations")
                        citations_data = [
                            {"Field": field, "Evidence": citation}
                            for field, citation in financials.citations.items()
                        ]
                        st.dataframe(citations_data, use_container_width=True, hide_index=True)
            
            st.divider()
        
        # Financial Ratios
        with st.container():
            st.header("Financial Ratios")
            st.dataframe(ratios, use_container_width=True, hide_index=True)
        
        st.divider()
        
        # Downloads
        with st.container():
            st.header("Export Results")
            
            company_name = financials.company if financials.company else "report"
            company_name = "".join(c for c in company_name if c.isalnum() or c in (' ', '-', '_')).strip()
            company_name = company_name.replace(' ', '_')[:50]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # JSON Download
            json_data = json.dumps(financials.model_dump(), indent=2, ensure_ascii=False)
            json_filename = f"{company_name}_financials_{timestamp}.json"
            st.download_button(
                label="Download as JSON",
                data=json_data,
                file_name=json_filename,
                mime="application/json",
                use_container_width=True
            )
            
            # CSV Download
            csv_data_list = []
            if financials.company:
                csv_data_list.append({"Metric": "Company", "Value": financials.company})
            if financials.period:
                csv_data_list.append({"Metric": "Period", "Value": financials.period})
            if financials.currency:
                csv_data_list.append({"Metric": "Currency", "Value": financials.currency})
            csv_data_list.append({"Metric": "", "Value": ""})
            
            csv_data_list.append({"Metric": "Income Statement", "Value": ""})
            if financials.revenue is not None:
                csv_data_list.append({"Metric": "Revenue", "Value": financials.revenue})
            if financials.cogs is not None:
                csv_data_list.append({"Metric": "Cost of Goods Sold (COGS)", "Value": financials.cogs})
            if financials.operating_income is not None:
                csv_data_list.append({"Metric": "Operating Income", "Value": financials.operating_income})
            if financials.net_income is not None:
                csv_data_list.append({"Metric": "Net Income", "Value": financials.net_income})
            csv_data_list.append({"Metric": "", "Value": ""})
            
            csv_data_list.append({"Metric": "Balance Sheet", "Value": ""})
            if financials.total_assets is not None:
                csv_data_list.append({"Metric": "Total Assets", "Value": financials.total_assets})
            if financials.total_liabilities is not None:
                csv_data_list.append({"Metric": "Total Liabilities", "Value": financials.total_liabilities})
            if financials.total_equity is not None:
                csv_data_list.append({"Metric": "Total Equity", "Value": financials.total_equity})
            if financials.current_assets is not None:
                csv_data_list.append({"Metric": "Current Assets", "Value": financials.current_assets})
            if financials.current_liabilities is not None:
                csv_data_list.append({"Metric": "Current Liabilities", "Value": financials.current_liabilities})
            if financials.cash_and_equivalents is not None:
                csv_data_list.append({"Metric": "Cash and Equivalents", "Value": financials.cash_and_equivalents})
            if financials.total_debt is not None:
                csv_data_list.append({"Metric": "Total Debt", "Value": financials.total_debt})
            csv_data_list.append({"Metric": "", "Value": ""})
            
            csv_data_list.append({"Metric": "Financial Ratios", "Value": ""})
            for ratio in ratios:
                csv_data_list.append({"Metric": ratio["Ratio"], "Value": ratio["Value"]})
            
            df = pd.DataFrame(csv_data_list)
            csv_data = df.to_csv(index=False, encoding='utf-8')
            csv_filename = f"{company_name}_financials_{timestamp}.csv"
            st.download_button(
                label="Download as CSV",
                data=csv_data,
                file_name=csv_filename,
                mime="text/csv",
                use_container_width=True
            )
        
        st.divider()
        
        # Raw JSON Data (conditional)
        if show_raw_output:
            with st.expander("Raw JSON Data"):
                financials_json = json.dumps(financials.model_dump(), indent=2, ensure_ascii=False)
                st.code(financials_json, language="json")
    
    else:
        # Empty state
        with st.container():
            st.info("Upload a PDF file and run extraction to view results here.")

# Footer
st.markdown("""
    <div class="footer">
        <p>Version 1.0 | Built by Tsegazeab</p>
    </div>
""", unsafe_allow_html=True)
