#!/usr/bin/env python3
import pdfplumber
import pandas as pd
from pathlib import Path
import json
import logging
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class TableExtractor:
    """Extract tables from PDF using pdfplumber"""

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    def extract_tables(self) -> List[Dict[str, Any]]:
        """Extract tables from all pages"""
        all_tables = []
        
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                tables = page.find_tables()
                
                if tables:
                    logger.info(f"Found {len(tables)} table(s) on page {page_num}")
                    
                    for table_num, table in enumerate(tables, start=1):
                        # Extract table as pandas DataFrame
                        df = table.to_dataframe()
                        
                        table_data = {
                            'page': page_num,
                            'table_index': table_num,
                            'rows': len(df),
                            'columns': len(df.columns),
                            'data': df.to_dict('records'),
                            'headers': df.columns.tolist()
                        }
                        
                        all_tables.append(table_data)
                        logger.info(f"  Table {table_num}: {len(df)} rows x {len(df.columns)} cols")
        
        logger.info(f"Total tables extracted: {len(all_tables)}")
        return all_tables

    def save_to_csv(self, tables: List[Dict[str, Any]], output_dir: Path):
        """Save each table to separate CSV file"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for table_data in tables:
            df = pd.DataFrame(table_data['data'])
            filename = f"page_{table_data['page']}_table_{table_data['table_index']}.csv"
            output_path = output_dir / filename
            df.to_csv(output_path, index=False)
            logger.info(f"Saved table to {output_path}")

    def save_to_excel(self, tables: List[Dict[str, Any]], output_file: Path):
        """Save all tables to a single Excel file"""
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            for table_data in tables:
                df = pd.DataFrame(table_data['data'])
                sheet_name = f"P{table_data['page']}_T{table_data['table_index']}"
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        logger.info(f"Saved all tables to {output_file}")

    def save_to_json(self, tables: List[Dict[str, Any]], output_dir: Path):
        """Save tables metadata and data to JSON"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_file = output_dir / "tables_metadata.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(tables, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved table metadata to {output_file}")

    def save_to_markdown(self, tables: List[Dict[str, Any]], output_file: Path):
        """Save tables to Markdown format"""
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for table_data in tables:
                f.write(f"\n### Page {table_data['page']}, Table {table_data['table_index']}\n\n")
                
                df = pd.DataFrame(table_data['data'])
                f.write(df.to_markdown(index=False))
                f.write("\n\n")
        
        logger.info(f"Saved tables to Markdown: {output_file}")
