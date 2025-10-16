"""
Streamlit web interface for invoice data extraction.
"""

import os
import sys
import streamlit as st
import pandas as pd
import json
import logging
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ocr import initialize_ocr
from app.parser import initialize_parser
from app.utils import (
    setup_logging,
    validate_file,
    save_output,
    init_directories
)

# Load configuration and setup logging
import yaml
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.yaml')
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)
setup_logging(config['logging'])
logger = logging.getLogger(__name__)

def initialize_session_state():
    """Initialize session state variables."""
    if 'processed_files' not in st.session_state:
        st.session_state.processed_files = []
    if 'current_results' not in st.session_state:
        st.session_state.current_results = None

def display_results(results):
    """
    Display extraction results in the Streamlit UI.
    
    Args:
        results: Dictionary of extracted data
    """
    st.subheader("Extracted Data")
    
    # Display basic fields
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Invoice Number:**", results.get('invoice_number', 'N/A'))
        st.write("**Vendor Name:**", results.get('vendor_name', 'N/A'))
    with col2:
        st.write("**Invoice Date:**", results.get('invoice_date', 'N/A'))
        st.write("**Total Amount:**", f"${results.get('total_amount', 'N/A')}")
    
    # Display line items if available
    if results.get('line_items'):
        st.subheader("Line Items")
        df = pd.DataFrame(results['line_items'])
        st.dataframe(df)
    
    # Show raw text in expander
    with st.expander("Show Raw Extracted Text"):
        st.text(results.get('raw_text', 'No raw text available'))

def main():
    """Main Streamlit application."""
    st.title("AI Invoice Data Extraction")
    st.write("Upload PDF invoices to extract structured data using OCR and NLP.")
    
    # Initialize session state
    initialize_session_state()
    
    # Initialize directories
    init_directories()
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Upload Invoice PDF",
        type=['pdf'],
        help="Upload a PDF invoice to extract data"
    )
    
    if uploaded_file:
        # Save uploaded file temporarily
        temp_dir = "temp"
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, uploaded_file.name)
        
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        
        try:
            if st.button("Extract Data"):
                with st.spinner("Processing invoice..."):
                    try:
                        # Initialize processors
                        ocr = initialize_ocr()
                        parser = initialize_parser()
                        
                        # Extract text using OCR
                        text = ocr.extract_text_from_pdf(temp_path)
                        
                        # Parse fields from text
                        results = parser.extract_fields(text, temp_path)
                        
                        # Save results
                        save_output(results, 'json')
                        
                        # Store in session state
                        st.session_state.current_results = results
                        if temp_path not in st.session_state.processed_files:
                            st.session_state.processed_files.append(temp_path)
                        
                        # Display results
                        display_results(results)
                        
                        # Download buttons
                        col1, col2 = st.columns(2)
                        with col1:
                            # JSON download
                            json_str = json.dumps(results, indent=2)
                            st.download_button(
                                "Download JSON",
                                json_str,
                                file_name="invoice_data.json",
                                mime="application/json"
                            )
                        
                        with col2:
                            # CSV download
                            df = pd.DataFrame([results])
                            if 'line_items' in df.columns:
                                df = df.drop('line_items', axis=1)
                            csv = df.to_csv(index=False)
                            st.download_button(
                                "Download CSV",
                                csv,
                                file_name="invoice_data.csv",
                                mime="text/csv"
                            )
                            
                    except Exception as e:
                        st.error(f"Error processing invoice: {str(e)}")
                        logger.error(f"Error processing invoice: {str(e)}")
        
        finally:
            # Clean up temporary file with retries
            import time
            max_retries = 5
            retry_delay = 1  # seconds
            
            for retry in range(max_retries):
                try:
                    if os.path.exists(temp_path):
                        os.close(os.open(temp_path, os.O_RDONLY))  # Force close any open handles
                        os.remove(temp_path)
                    break
                except (PermissionError, OSError) as e:
                    if retry == max_retries - 1:  # Last retry
                        logger.warning(f"Could not remove temporary file {temp_path}: {str(e)}")
                    else:
                        time.sleep(retry_delay)
    
    # Show processing history
    if st.session_state.processed_files:
        with st.expander("Processing History"):
            for file_path in st.session_state.processed_files:
                st.write(f"- {os.path.basename(file_path)}")

if __name__ == "__main__":
    main()