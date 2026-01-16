#!/usr/bin/env python3
import pdfplumber
import pandas as pd
import json
from pathlib import Path
from typing import List, Dict, Any
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class TextExtractor:
    """Extract text from PDF using pdfplumber"""

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    def extract_text(self) -> Dict[int, str]:
        """Extract text from all pages"""
        text_by_page = {}
        
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text:
                    text_by_page[page_num] = text
                    logger.info(f"Extracted text from page {page_num}: {len(text)} characters")
                else:
                    logger.warning(f"No text found on page {page_num}")
        
        return text_by_page

    def extract_text_simple(self) -> str:
        """Extract all text as a single string"""
        with pdfplumber.open(self.pdf_path) as pdf:
            return pdf.extract_text()

    def save_to_file(self, output_dir: Path) -> Path:
        """Save extracted text to file"""
        text_data = self.extract_text()
        
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "extracted_text.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(text_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved extracted text to {output_file}")
        
        # Also save as plain text
        txt_file = output_dir / "extracted_text.txt"
        with open(txt_file, 'w', encoding='utf-8') as f:
            for page_num, text in text_data.items():
                f.write(f"\n{'='*60}\n")
                f.write(f"Page {page_num}\n")
                f.write(f"{'='*60}\n\n")
                f.write(text)
                f.write("\n\n")
        
        return output_file
