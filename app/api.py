"""
Flask REST API for invoice data extraction.
"""

import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import yaml
import logging
from werkzeug.utils import secure_filename
from .ocr import initialize_ocr
from .parser import initialize_parser
from .utils import (
    setup_logging,
    validate_file,
    save_output,
    create_error_response,
    create_success_response
)

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Set up logging
setup_logging(config['logging'])
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize OCR and parser
ocr_processor = initialize_ocr()
invoice_parser = initialize_parser()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200

@app.route('/extract_invoice', methods=['POST'])
def extract_invoice():
    """
    Extract data from invoice PDF.
    
    Expects multipart/form-data with PDF file.
    Returns JSON with extracted data.
    """
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return create_error_response("No file uploaded")
            
        file = request.files['file']
        if file.filename == '':
            return create_error_response("No file selected")
            
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join('/tmp', filename)
        file.save(temp_path)
        
        # Validate file
        if not validate_file(temp_path):
            os.remove(temp_path)
            return create_error_response("Invalid file format. Please upload a PDF.")
        
        try:
            # Extract text using OCR
            text = ocr_processor.extract_text_from_pdf(temp_path)
            
            # Parse fields from text
            extracted_data = invoice_parser.extract_fields(text, temp_path)
            
            # Save output
            output_path = save_output(extracted_data, 'json')
            
            # Add file paths to response
            extracted_data['output_path'] = output_path
            
            return create_success_response(extracted_data)
            
        finally:
            # Clean up temporary file
            os.remove(temp_path)
            
    except Exception as e:
        logger.error(f"Error processing invoice: {str(e)}")
        return create_error_response(f"Error processing invoice: {str(e)}")

def run_api():
    """Run Flask API server."""
    app.run(
        host=config['api']['host'],
        port=config['api']['port']
    )