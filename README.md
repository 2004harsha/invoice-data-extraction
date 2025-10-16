# AI Invoice Data Extraction System

A powerful end-to-end solution for extracting structured data from PDF invoices using OCR and NLP techniques.

## Features

- PDF invoice processing using OCR (Tesseract)
- Intelligent field extraction (invoice number, vendor, date, amount)
- Line item table extraction
- Clean and modern Streamlit web interface
- RESTful API endpoint for programmatic access
- Support for multiple output formats (JSON, CSV)
- Detailed logging and error handling
- Configurable regex patterns for field extraction

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd invoice-extractor
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

Optional: If you want line-item table extraction (advanced), install Camelot separately. Camelot requires additional system libraries and may be difficult to install on Windows.

```bash
# On Linux (recommended):
pip install "camelot-py[cv]"

# On Windows: see Camelot docs — if Camelot is unavailable the app will still run but table extraction will be skipped.
```

3. Install Tesseract OCR:
   - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - Linux: `sudo apt-get install tesseract-ocr`
   - Mac: `brew install tesseract`

4. Set environment variables:
```bash
# Windows
set TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

# Linux/Mac
export TESSERACT_PATH=/usr/bin/tesseract
```

## Usage

### Running the Streamlit Web Interface

```bash
streamlit run webapp/streamlit_app.py
```

The web interface will be available at `http://localhost:8501`

### Running the Flask API

```bash
python -c "from app.api import run_api; run_api()"
```

The API will be available at `http://localhost:5000`

### API Endpoints

- `POST /extract_invoice`
  - Accepts multipart/form-data with a PDF file
  - Returns JSON with extracted data

Example API usage:
```python
import requests

url = 'http://localhost:5000/extract_invoice'
files = {'file': open('invoice.pdf', 'rb')}
response = requests.post(url, files=files)
data = response.json()
```

## Project Structure

```
invoice-extractor/
├── app/
│   ├── ocr.py               # OCR and PDF-to-text logic  
│   ├── parser.py            # Regex and NLP-based field extraction  
│   ├── utils.py             # Helpers: cleanup, validation, file handling  
│   ├── api.py               # Flask REST API for programmatic extraction  
│
├── webapp/
│   ├── streamlit_app.py     # Streamlit UI (upload → extract → show results)  
│
├── data/
│   ├── sample_invoices/     # Example PDFs  
│   └── output/              # Saved CSV/JSON outputs  
│
├── requirements.txt         # All dependencies  
├── README.md               # Documentation  
└── config.yaml            # Regex patterns, field definitions  
```

## Configuration

Edit `config.yaml` to customize:
- Regex patterns for field extraction
- Date and currency format validation
- OCR settings
- API configuration
- Logging preferences

## Development

To contribute to the project:

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

2. Install development dependencies:
```bash
pip install -r requirements.txt
```

3. Make your changes and test thoroughly
4. Submit a pull request

## Deployment

### Streamlit Cloud

1. Push your code to GitHub
2. Sign up for [Streamlit Cloud](https://streamlit.io/cloud)
3. Connect your repository
4. Deploy the `webapp/streamlit_app.py`

### Render

1. Create a `render.yaml` configuration
2. Connect your GitHub repository to Render
3. Deploy both web service and API

## License

MIT License