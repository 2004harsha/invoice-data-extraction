"""
Utility functions for file handling, text cleanup, and validation.
"""

import os
import logging
from typing import Dict, Optional
import json
import pandas as pd
from datetime import datetime
from pathlib import Path

# Configure logging
logger = logging.getLogger(__name__)

def setup_logging(config: dict):
    """
    Set up logging configuration.
    
    Args:
        config: Logging configuration dictionary
    """
    logging.basicConfig(
        level=config['level'],
        format=config['format'],
        datefmt=config['date_format']
    )

def clean_text(text: str) -> str:
    """
    Clean and normalize extracted text.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    # Remove excessive whitespace
    text = ' '.join(text.split())
    
    # Remove special characters but keep necessary punctuation
    text = ''.join(char for char in text if char.isprintable())
    
    return text.strip()

def validate_file(file_path: str, allowed_extensions: set = {'.pdf'}) -> bool:
    """
    Validate file type and existence.
    
    Args:
        file_path: Path to file
        allowed_extensions: Set of allowed file extensions
        
    Returns:
        True if file is valid, False otherwise
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
            
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in allowed_extensions:
            logger.error(f"Invalid file extension: {ext}")
            return False
            
        return True
    except Exception as e:
        logger.error(f"Error validating file: {str(e)}")
        return False

def save_output(data: Dict, output_format: str = 'json', output_dir: str = 'data/output') -> str:
    """
    Save extracted data to file.
    
    Args:
        data: Dictionary of extracted data
        output_format: Format to save ('json' or 'csv')
        output_dir: Directory to save output
        
    Returns:
        Path to saved file
    """
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_filename = f"invoice_data_{timestamp}"
        
        if output_format.lower() == 'json':
            output_path = os.path.join(output_dir, f"{base_filename}.json")
            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        elif output_format.lower() == 'csv':
            output_path = os.path.join(output_dir, f"{base_filename}.csv")
            # Convert dict to DataFrame for CSV export
            df = pd.DataFrame([data])
            # Handle nested line_items
            if 'line_items' in data and data['line_items']:
                df = df.drop('line_items', axis=1)
                line_items_df = pd.DataFrame(data['line_items'])
                line_items_path = os.path.join(output_dir, f"{base_filename}_line_items.csv")
                line_items_df.to_csv(line_items_path, index=False)
            df.to_csv(output_path, index=False)
            
        else:
            raise ValueError(f"Unsupported output format: {output_format}")
            
        logger.info(f"Output saved to: {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Error saving output: {str(e)}")
        raise

def create_error_response(error_msg: str, status_code: int = 400) -> tuple:
    """
    Create standardized error response.
    
    Args:
        error_msg: Error message
        status_code: HTTP status code
        
    Returns:
        Tuple of (response_dict, status_code)
    """
    response = {
        'success': False,
        'error': error_msg
    }
    return response, status_code

def create_success_response(data: dict) -> tuple:
    """
    Create standardized success response.
    
    Args:
        data: Response data
        
    Returns:
        Tuple of (response_dict, status_code)
    """
    response = {
        'success': True,
        'data': data
    }
    return response, 200

def init_directories():
    """Create necessary directories if they don't exist."""
    dirs = ['data/sample_invoices', 'data/output']
    for dir_path in dirs:
        os.makedirs(dir_path, exist_ok=True)
        logger.info(f"Created directory: {dir_path}")