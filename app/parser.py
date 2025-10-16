"""
Parser module for extracting structured data from OCR text using regex and NLP.
"""

import re
import logging
from typing import Dict, Optional, List
import yaml
from datetime import datetime
import textdistance
import pandas as pd

# Camelot is an optional dependency (heavy native dependencies). Import safely.
try:
    import camelot
    _HAS_CAMELOT = True
except Exception:
    camelot = None
    _HAS_CAMELOT = False

# Configure logging
logger = logging.getLogger(__name__)

def load_config() -> dict:
    """Load configuration from config.yaml file."""
    with open('config.yaml', 'r') as f:
        return yaml.safe_load(f)

class InvoiceParser:
    """Parser class for extracting structured data from invoice text."""
    
    def __init__(self):
        """Initialize parser with regex patterns and validation rules."""
        config = load_config()
        self.patterns = config['patterns']
        self.validation = config['validation']
    
    def extract_field(self, text: str, patterns: List[str]) -> Optional[str]:
        """
        Extract field using multiple regex patterns.
        
        Args:
            text: Input text to search
            patterns: List of regex patterns
            
        Returns:
            Extracted field value or None if not found
        """
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def validate_date(self, date_str: str) -> Optional[str]:
        """
        Validate and standardize date format.
        
        Args:
            date_str: Date string to validate
            
        Returns:
            Standardized date string or None if invalid
        """
        if not date_str:
            return None
            
        for date_format in self.validation['date_formats']:
            try:
                date_obj = datetime.strptime(date_str, date_format)
                return date_obj.strftime('%Y-%m-%d')
            except ValueError:
                continue
        return None
    
    def validate_amount(self, amount_str: str) -> Optional[float]:
        """
        Validate and standardize amount format.
        
        Args:
            amount_str: Amount string to validate
            
        Returns:
            Float amount or None if invalid
        """
        if not amount_str:
            return None
            
        # Remove currency symbols and whitespace
        amount_str = re.sub(r'[^\d.,]', '', amount_str)
        
        for pattern in self.validation['currency_formats']:
            if re.match(pattern, amount_str):
                try:
                    # Convert to float, handling different decimal separators
                    amount_str = amount_str.replace(',', '')
                    return float(amount_str)
                except ValueError:
                    continue
        return None
    
    def extract_line_items(self, pdf_path: str) -> Optional[pd.DataFrame]:
        """
        Extract line items table from PDF using Camelot.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            DataFrame with line items or None if extraction fails
        """
        # If camelot isn't available, skip table extraction gracefully.
        if not _HAS_CAMELOT:
            logger.warning("camelot is not installed; skipping line-item table extraction.")
            return None

        try:
            # Try to extract tables using Camelot
            tables = camelot.read_pdf(pdf_path, pages='all')

            if len(tables) == 0:
                logger.warning("No tables found in PDF")
                return None

            # Combine all tables into one DataFrame
            dfs = []
            for table in tables:
                df = table.df
                # Basic cleaning
                df = df.replace('', pd.NA).dropna(how='all')
                dfs.append(df)

            return pd.concat(dfs, ignore_index=True) if dfs else None

        except Exception as e:
            logger.error(f"Error extracting tables: {str(e)}")
            return None
    
    def extract_fields(self, text: str, pdf_path: Optional[str] = None) -> Dict:
        """
        Extract all fields from invoice text.
        
        Args:
            text: OCR text from invoice
            pdf_path: Optional path to PDF for table extraction
            
        Returns:
            Dictionary with extracted fields
        """
        try:
            # Extract basic fields
            invoice_number = self.extract_field(text, self.patterns['invoice_number'])
            vendor_name = self.extract_field(text, self.patterns['vendor_name'])
            date_str = self.extract_field(text, self.patterns['invoice_date'])
            amount_str = self.extract_field(text, self.patterns['total_amount'])
            
            # Validate date and amount
            invoice_date = self.validate_date(date_str)
            total_amount = self.validate_amount(amount_str)
            
            # Extract line items if PDF path provided
            line_items = None
            if pdf_path:
                line_items_df = self.extract_line_items(pdf_path)
                if line_items_df is not None:
                    line_items = line_items_df.to_dict('records')
            
            return {
                'invoice_number': invoice_number,
                'vendor_name': vendor_name,
                'invoice_date': invoice_date,
                'total_amount': total_amount,
                'line_items': line_items,
                'raw_text': text  # Include raw text for reference
            }
            
        except Exception as e:
            logger.error(f"Error extracting fields: {str(e)}")
            raise

def initialize_parser() -> InvoiceParser:
    """Initialize and return parser instance."""
    return InvoiceParser()