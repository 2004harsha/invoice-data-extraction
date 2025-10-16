"""
OCR and PDF-to-text conversion module for invoice processing.
"""

import os
import logging
from typing import List, Optional
import yaml
import pytesseract
from PIL import Image
import numpy as np
import cv2
import pypdfium2 as pdfium
import io

# Configure logging
logger = logging.getLogger(__name__)

def load_config() -> dict:
    """Load configuration from config.yaml file."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

class OCRProcessor:
    """Handles PDF to text conversion using OCR."""
    
    def __init__(self):
        """Initialize OCR processor with configuration."""
        self.config = load_config()['ocr']
        self.setup_tesseract()
    
    def setup_tesseract(self):
        """Configure Tesseract settings."""
        if os.environ.get('TESSERACT_PATH'):
            pytesseract.pytesseract.tesseract_cmd = os.environ.get('TESSERACT_PATH')
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed image as numpy array
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to preprocess the image
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        
        # Apply dilation to connect text components
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
        gray = cv2.dilate(gray, kernel, iterations=1)
        
        return gray
    
    def pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """
        Convert PDF file to list of PIL Images using pypdfium2.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of PIL Images
        """
        try:
            logger.info(f"Converting PDF to images: {pdf_path}")
            # Load the PDF document
            pdf = pdfium.PdfDocument(pdf_path)
            images = []
            
            # Convert each page to an image
            for page_number in range(len(pdf)):
                page = pdf[page_number]
                # Render page to image (bitmap)
                bitmap = page.render(
                    scale=2.0,  # 2x zoom for better quality
                    rotation=0
                )
                # Convert to PIL Image
                pil_image = bitmap.to_pil()
                images.append(pil_image)
                
            return images
            
        except Exception as e:
            logger.error(f"Error converting PDF to images: {str(e)}")
            raise
    
    def extract_text_from_image(self, image: Image.Image) -> str:
        """
        Extract text from a single image using OCR.
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text as string
        """
        try:
            # Convert PIL image to numpy array for preprocessing
            image_np = np.array(image)
            
            # Preprocess the image
            processed_image = self.preprocess_image(image_np)
            
            # Perform OCR
            custom_config = f'--oem {self.config["oem"]} --psm {self.config["psm"]}'
            text = pytesseract.image_to_string(
                processed_image,
                lang=self.config['lang'],
                config=custom_config
            )
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error in OCR processing: {str(e)}")
            raise
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF file using OCR.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text as string
        """
        try:
            logger.info("Converting PDF to images and performing OCR")
            images = self.pdf_to_images(pdf_path)
            text = "\n".join([
                self.extract_text_from_image(image)
                for image in images
            ])
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            raise

def initialize_ocr() -> OCRProcessor:
    """Initialize and return OCR processor instance."""
    return OCRProcessor()