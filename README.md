# AI Financial Statement Analyzer

A Streamlit application that extracts structured financial data from PDF financial statements using OpenAI's GPT models. The system processes uploaded PDFs, extracts key financial metrics (revenue, assets, liabilities, equity), normalizes units, computes financial ratios, and validates data quality. Results include confidence scores, source citations, and can be exported as JSON or CSV.

## Features

- **Structured Data Extraction**: Extracts 14 financial fields using GPT-4o-mini with JSON schema enforcement
- **Evidence Citations**: Provides source text snippets for each extracted value
- **Confidence Tracking**: Assigns low/medium/high confidence levels per field
- **Financial Ratios**: Computes 7 key ratios (gross margin, operating margin, net margin, current ratio, debt-to-equity, ROA, ROE)
- **Data Validation**: Validates balance sheet identity, ratio ranges, and extraction completeness
- **Scale Normalization**: Automatically detects and normalizes values in thousands or millions
- **Export Formats**: Download results as JSON or CSV

## How It Works

1. **PDF Upload** → User uploads financial statement PDF
2. **Text Extraction** → PyMuPDF extracts text (up to 60 pages)
3. **Scale Detection** → Pattern matching identifies units (thousands/millions)
4. **AI Extraction** → OpenAI API extracts structured data matching Financials schema
5. **Normalization** → Values scaled to base units
6. **Ratio Calculation** → Financial ratios computed from extracted values
7. **Validation** → Automated checks flag data quality issues
8. **Display & Export** → Results shown in UI with download options

## Setup and Run

### Prerequisites

- Python 3.8+
- OpenAI API key

### Installation

#### Local Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ai-financial-statement-analyzer.git
   cd ai-financial-statement-analyzer
   ```

2. **Create virtual environment**:
   
   **Windows**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   
   **macOS/Linux**:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API key**:

   Create `.streamlit/secrets.toml`:
   ```toml
   [openai]
   api_key = "sk-your-api-key-here"
   ```

   Or set environment variable:
   
   **Windows**:
   ```powershell
   $env:OPENAI_API_KEY = "sk-your-api-key-here"
   ```
   
   **macOS/Linux**:
   ```bash
   export OPENAI_API_KEY="sk-your-api-key-here"
   ```

5. **Run application**:
   ```bash
   streamlit run app.py
   ```

6. **Access**: Open `http://localhost:8501` in browser

#### Deploy to Streamlit Cloud

1. **Push to GitHub**: 
   - Create a new repository on GitHub
   - Push your code to the repository

2. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Connect your GitHub account and select your repository
   - Set the main file path to `app.py`
   - Click "Deploy"

3. **Configure Secrets**:
   - In your Streamlit Cloud app settings, go to "Secrets"
   - Add your OpenAI API key:
     ```toml
     [openai]
     api_key = "sk-your-api-key-here"
     ```

4. **Your app is live!** Streamlit Cloud will provide a public URL for your app.

## Testing with a 10-K PDF

1. **Download a 10-K filing**:
   - Visit [SEC EDGAR](https://www.sec.gov/edgar/searchedgar/companysearch.html)
   - Search for a company (e.g., "Apple Inc")
   - Find a recent 10-K filing
   - Download the PDF

2. **Upload to app**:
   - Click "Upload a PDF file"
   - Select the downloaded 10-K PDF
   - Wait for text extraction to complete

3. **Run extraction**:
   - Click "Run AI Extraction"
   - Review extracted data in the "Run Summary" section
   - Check validation warnings if any
   - Expand "Confidence & Evidence" to see citations

4. **Verify results**:
   - Compare extracted values against the PDF
   - Review ratios for reasonableness
   - Check citations to verify source accuracy

## Limitations

- **Extraction Accuracy**: LLM extraction may miss fields or misinterpret values, especially with non-standard formats
- **Manual Verification Required**: Citations and validation warnings should be reviewed for accuracy
- **PDF Quality Dependent**: Text extraction quality varies with PDF structure and OCR accuracy
- **Scale Detection**: Pattern-based detection may not catch all formatting variations
- **Single Document**: Processes one PDF at a time

## Roadmap

- **Comparison Mode**: Side-by-side analysis of multiple periods or companies
- **EDGAR Integration**: Direct fetch and analysis of SEC filings from EDGAR database
- **Enhanced Table Extraction**: Improved handling of tabular data in PDFs
- **Evaluation Framework**: Quantitative accuracy metrics and benchmarking
- **Multi-Format Support**: Excel and CSV input formats

## Technology Stack

- Python 3, Streamlit, PyMuPDF, OpenAI API, Pydantic, Pandas

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

**Tsegazeab**

## Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Uses [OpenAI GPT models](https://platform.openai.com/) for intelligent extraction
- PDF processing powered by [PyMuPDF](https://pymupdf.readthedocs.io/)
