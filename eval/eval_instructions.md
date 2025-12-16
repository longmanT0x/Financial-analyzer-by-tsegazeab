# Evaluation Guide

This guide explains how to measure the accuracy of the AI Financial Statement Analyzer using a 5-PDF test set.

## Why Evaluate?

Quantitative evaluation demonstrates the system's reliability and helps identify areas for improvement. This evaluation framework allows you to measure extraction accuracy against manually verified ground truth data.

## Step 1: Select 5 PDF Financial Statements

Choose 5 diverse financial statement PDFs:

**Recommended Selection:**
- 2-3 annual reports (10-K filings) from different industries
- 1-2 quarterly reports (10-Q filings)
- Mix of company sizes (small, medium, large)
- Different industries (tech, manufacturing, services, etc.)

**Quality Criteria:**
- ✅ Clear, readable PDFs (not scanned images)
- ✅ Complete financial statements (income statement + balance sheet)
- ✅ Different formats/styles to test robustness

**Avoid:**
- ❌ Poor quality scans
- ❌ Incomplete statements
- ❌ Non-standard formats

## Step 2: Create Ground Truth Data

1. **Copy the template**: Copy `ground_truth_template.csv` to `ground_truth.csv`

2. **For each PDF, manually extract values**:
   - Open the PDF financial statement
   - Locate each field in the document
   - Enter the **exact numeric value** as it appears
   - **Important**: Note the scale/units (thousands, millions, etc.)

3. **Fill in the CSV**:
   - `company`: Company name
   - `period`: Reporting period (e.g., `2023-12-31`, `Q3 2023`)
   - `currency`: Currency code (e.g., `USD`, `EUR`)
   - `revenue`: Total revenue value
   - `net_income`: Net income value
   - `total_assets`: Total assets value
   - `total_liabilities`: Total liabilities value
   - `total_equity`: Total equity value
   - `notes`: Any observations about data quality or extraction challenges

4. **Normalize values**: Convert all values to base units (not thousands/millions):
   - If values are in **thousands**: multiply by 1,000
   - If values are in **millions**: multiply by 1,000,000
   - Update the CSV with normalized values

## Step 3: Run AI Extraction

**Option A: Automated Script (Recommended)**
1. Place all PDFs in `eval/pdfs/` directory
2. Set your OpenAI API key as environment variable: `OPENAI_API_KEY=your_key`
3. Run the evaluation script:
   ```bash
   python eval/run_eval.py
   ```
4. The script will process all PDFs and generate `eval/results.csv`
5. If `ground_truth.csv` exists, it will automatically compare and show accuracy metrics

**Option B: Manual (via UI)**
1. Upload each PDF to the app
2. Click "Run AI Extraction"
3. Download the extracted results as JSON
4. Save the JSON file (e.g., `company1_extracted.json`)

## Step 4: Calculate Accuracy

### Manual Comparison

For each field in each PDF:

1. **Compare values**: Ground truth vs. extracted value
2. **Calculate error**: 
   - Absolute error: `|extracted - ground_truth|`
   - Relative error: `|extracted - ground_truth| / ground_truth * 100%`

3. **Categorize results**:
   - ✅ **Correct**: Within 1% relative error (or exact match)
   - ⚠️ **Close**: Within 5% relative error
   - ❌ **Incorrect**: >5% relative error or missing

### Key Metrics

- **Field-level accuracy**: % of fields extracted correctly per PDF
- **Overall accuracy**: % of all fields extracted correctly across all 5 PDFs
- **Completeness**: % of fields that were extracted (not null) vs. available in ground truth

## Step 5: Document Results

Create a summary with:

- **Overall accuracy percentage** (e.g., "85% of fields extracted within 1% error")
- **Field-by-field breakdown**: Which fields are most/least accurate
- **Common error patterns**: What types of mistakes occur
- **Findings**: What works well, what needs improvement

## Example Ground Truth Entry

```csv
company,period,currency,revenue,net_income,total_assets,total_liabilities,total_equity,notes
TechCorp Inc,2023-12-31,USD,5000000000,800000000,10000000000,4000000000,6000000000,Values in millions - normalized to base units
```

## Tips

- **Double-check entries**: Financial statements can be complex
- **Note the location**: Where in the document did you find each value?
- **Document edge cases**: Missing fields, unusual formats, footnotes
- **Verify consistency**: Related fields should make sense together

## Interpreting Results

**Good Performance:**
- Overall accuracy >80%
- Most fields within 1-5% error
- High completeness (>90% of available fields extracted)

**Areas for Improvement:**
- Fields with <70% accuracy
- Systematic errors (e.g., always missing certain field types)
- Scale detection failures

This evaluation framework provides quantitative evidence of the system's performance and demonstrates a data-driven approach to development.
