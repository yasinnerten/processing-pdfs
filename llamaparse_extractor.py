#!/usr/bin/env python3
"""
PDF extraction using LlamaParse with Pydantic v1 compatibility
"""
import sys

# Ensure Pydantic v1 compatibility before any imports
try:
    import pydantic
    if hasattr(pydantic, 'VERSION') and pydantic.VERSION.startswith('2'):
        import pydantic.v1 as pydantic
        sys.modules['pydantic'] = pydantic
except (ImportError, AttributeError):
    pass

import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
import json
import logging
from llama_cloud_services import LlamaParse
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class LlamaParseExtractor:
    """Extract content from PDFs using LlamaParse"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize LlamaParse extractor
        
        Args:
            api_key: LlamaParse API key. If None, will try to load from .env file
        """
        load_dotenv()
        
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = None  # LlamaParse will look for LLAMA_CLOUD_API_KEY env var
        
        # Validate API key
        if not self.api_key:
            import os
            env_key = os.getenv('LLAMA_CLOUD_API_KEY')
            if env_key and env_key != 'your_api_key_here':
                self.api_key = env_key
            else:
                logger.error("❌ No valid LlamaParse API key found!")
                logger.error("Please set LLAMA_CLOUD_API_KEY in your .env file")
                raise ValueError("LlamaParse API key is required")
        
        self.parser = None

    def get_parser(self, result_type: str = "markdown"):
        """Get or create LlamaParse instance"""
        if self.parser is None:
            self.parser = LlamaParse(
                api_key=self.api_key,
                result_type=result_type,
                num_workers=4,
                verbose=True,
                language="en",
                do_not_cache=False  # Set to True for sensitive documents
            )
        return self.parser

    def parse_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Parse a single PDF file
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing parsed content and metadata
        """
        logger.info(f"Parsing PDF: {pdf_path}")
        
        try:
            parser = self.get_parser()
            result = parser.parse(pdf_path)
            
            # Log result structure for debugging
            logger.debug(f"Result type: {type(result)}")
            logger.debug(f"Result attributes: {[attr for attr in dir(result) if not attr.startswith('_')]}")
            
            # Extract basic data
            parsed_data = {
                'file_path': pdf_path,
                'file_name': Path(pdf_path).name,
                'success': True,
                'markdown': None,
                'text': None,
                'pages': [],
                'metadata': {}
            }
            
            # Extract text/markdown using JobResult methods
            try:
                # Try to get markdown content
                markdown_content = result.get_markdown()
                if markdown_content:
                    parsed_data['markdown'] = markdown_content
                    parsed_data['text'] = markdown_content  # Also store as text
                    logger.info(f"✅ Extracted {len(markdown_content)} characters of markdown text")
                else:
                    logger.warning("⚠️ No markdown content found")
            except Exception as e:
                logger.warning(f"⚠️ Could not extract markdown: {e}")

            # Try to extract page-by-page data if available
            if hasattr(result, 'pages') and result.pages:
                logger.info(f"📄 Found {len(result.pages)} pages in result")
                for i, page in enumerate(result.pages):
                    page_data = {
                        'page_number': i + 1,
                        'text': '',
                        'images': [],
                        'tables': []
                    }

                    # Handle different page formats - LlamaParse returns page objects
                    try:
                        if hasattr(page, 'text') and page.text:
                            page_data['text'] = page.text
                        elif hasattr(page, 'content') and page.content:
                            page_data['text'] = page.content
                        elif isinstance(page, dict):
                            page_data['text'] = page.get('text', page.get('content', ''))
                            page_data['images'] = page.get('images', [])
                            page_data['tables'] = page.get('tables', [])
                        else:
                            logger.debug(f"Page {i+1} format: {type(page)} - available attrs: {dir(page)}")
                    except Exception as e:
                        logger.debug(f"Could not extract page {i+1} content: {e}")

                    parsed_data['pages'].append(page_data)

                # Check if any pages have images or tables
                total_images = sum(len(page.get('images', [])) for page in parsed_data['pages'])
                total_tables = sum(len(page.get('tables', [])) for page in parsed_data['pages'])

                if total_images > 0:
                    logger.info(f"🖼️ Found {total_images} images across pages")
                if total_tables > 0:
                    logger.info(f"📊 Found {total_tables} tables across pages")

            else:
                logger.info("ℹ️ No page-by-page data available - content available via get_markdown()")
            
            # Extract metadata if available
            for attr in ['metadata', 'info', 'document_info']:
                if hasattr(result, attr):
                    parsed_data['metadata'][attr] = getattr(result, attr)
                    break
            
            logger.info(f"✅ Successfully parsed: {pdf_path}")
            return parsed_data
            
        except Exception as e:
            logger.error(f"❌ Error parsing PDF {pdf_path}: {str(e)}")
            return {
                'file_path': pdf_path,
                'file_name': Path(pdf_path).name,
                'error': str(e),
                'success': False
            }

    def parse_with_preset(self, pdf_path: str, preset: str = "default") -> Dict[str, Any]:
        """
        Parse PDF with specific preset mode
        
        Presets:
        - "default": Balanced parsing
        - "fast": Fast text extraction
        - "high_quality": High quality with images and tables
        - "invoice": Optimized for invoices
        """
        logger.info(f"Parsing PDF with preset '{preset}': {pdf_path}")
        
        try:
            parser = LlamaParse(
                api_key=self.api_key,
                result_type="markdown",
                num_workers=4,
                verbose=True,
                language="en",
                parsing_instruction=f"Use {preset} preset for optimal extraction"
            )
            
            result = parser.parse(pdf_path)
            
            parsed_data = {
                'file_path': pdf_path,
                'preset': preset,
                'markdown': result.text if hasattr(result, 'text') else None,
                'pages': []
            }
            
            logger.info(f"Successfully parsed with preset '{preset}': {pdf_path}")
            return parsed_data
            
        except Exception as e:
            logger.error(f"Error parsing PDF with preset {preset}: {str(e)}")
            return {
                'file_path': pdf_path,
                'preset': preset,
                'error': str(e),
                'success': False
            }

    async def parse_multiple_pdfs_async(self, pdf_paths: List[str]) -> List[Dict[str, Any]]:
        """Parse multiple PDFs asynchronously"""
        logger.info(f"Parsing {len(pdf_paths)} PDFs asynchronously...")
        
        parser = self.get_parser()
        results = []
        
        for pdf_path in pdf_paths:
            try:
                result = await parser.aparse(pdf_path)
                parsed_data = {
                    'file_path': pdf_path,
                    'markdown': result.text if hasattr(result, 'text') else None,
                    'success': True
                }
                results.append(parsed_data)
                logger.info(f"Successfully parsed: {pdf_path}")
            except Exception as e:
                logger.error(f"Error parsing {pdf_path}: {str(e)}")
                results.append({
                    'file_path': pdf_path,
                    'error': str(e),
                    'success': False
                })
        
        return results

    def save_result(self, parsed_data: Dict[str, Any], output_dir: Path):
        """Save parsed results to files"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        file_name = Path(parsed_data['file_path']).stem
        
        # Check if parsing was successful
        if not parsed_data.get('success', False):
            logger.error(f"❌ Skipping save for failed parse: {file_name}")
            return
        
        # Save as JSON
        json_file = output_dir / f"{file_name}_parsed.json"
        try:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(parsed_data, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Saved JSON: {json_file}")
        except Exception as e:
            logger.error(f"❌ Failed to save JSON: {e}")
        
        # Save markdown
        if parsed_data.get('markdown'):
            md_file = output_dir / f"{file_name}_parsed.md"
            try:
                with open(md_file, 'w', encoding='utf-8') as f:
                    f.write(parsed_data['markdown'])
                logger.info(f"✅ Saved Markdown: {md_file}")
            except Exception as e:
                logger.error(f"❌ Failed to save Markdown: {e}")
        elif parsed_data.get('text'):
            # Fallback to text if no markdown
            md_file = output_dir / f"{file_name}_parsed.md"
            try:
                with open(md_file, 'w', encoding='utf-8') as f:
                    f.write(parsed_data['text'])
                logger.info(f"✅ Saved Text as Markdown: {md_file}")
            except Exception as e:
                logger.error(f"❌ Failed to save Text as Markdown: {e}")
        
        # Extract and save images separately if available
        if parsed_data.get('pages'):
            images_dir = output_dir / f"{file_name}_images"
            self._extract_images(parsed_data, images_dir)
        
        # Extract and save tables separately if available
        if parsed_data.get('pages'):
            tables_dir = output_dir / f"{file_name}_tables"
            self._extract_tables(parsed_data, tables_dir)

    def _extract_images(self, parsed_data: Dict[str, Any], output_dir: Path):
        """Extract and save images from parsed data"""
        import base64
        
        output_dir.mkdir(parents=True, exist_ok=True)
        images_found = 0
        
        for page in parsed_data.get('pages', []):
            page_num = page.get('page_number', 0)
            page_images = page.get('images', [])
            
            if not page_images:
                continue
            
            logger.info(f"📸 Found {len(page_images)} images on page {page_num}")
            
            for img_idx, image in enumerate(page_images):
                try:
                    # Handle different image formats
                    if isinstance(image, dict) and 'data' in image:
                        # Decode base64 image data
                        image_data = base64.b64decode(image['data'])
                        
                        # Determine file extension
                        ext = image.get('format', 'png')
                        filename = f"page_{page_num}_image_{img_idx + 1}.{ext}"
                        output_path = output_dir / filename
                        
                        with open(output_path, 'wb') as f:
                            f.write(image_data)
                        
                        logger.info(f"✅ Saved image: {output_path}")
                        images_found += 1
                    
                    elif isinstance(image, str) and image.startswith('data:image'):
                        # Handle data URI format
                        import re
                        match = re.match(r'data:image/(\w+);base64,(.+)', image)
                        if match:
                            ext = match.group(1)
                            image_data = base64.b64decode(match.group(2))
                            filename = f"page_{page_num}_image_{img_idx + 1}.{ext}"
                            output_path = output_dir / filename
                            
                            with open(output_path, 'wb') as f:
                                f.write(image_data)
                            
                            logger.info(f"✅ Saved image: {output_path}")
                            images_found += 1
                
                except Exception as e:
                    logger.error(f"❌ Failed to save image {img_idx} on page {page_num}: {e}")
        
        if images_found == 0:
            logger.info("ℹ️ No images found or extracted")
        else:
            logger.info(f"✅ Extracted {images_found} images total")

    def _extract_tables(self, parsed_data: Dict[str, Any], output_dir: Path):
        """Extract and save tables from parsed data"""
        import pandas as pd
        
        output_dir.mkdir(parents=True, exist_ok=True)
        tables_found = 0
        
        for page in parsed_data.get('pages', []):
            page_num = page.get('page_number', 0)
            page_tables = page.get('tables', [])
            
            if not page_tables:
                continue
            
            logger.info(f"📊 Found {len(page_tables)} tables on page {page_num}")
            
            for table_idx, table in enumerate(page_tables):
                try:
                    # Handle different table formats
                    if isinstance(table, dict):
                        if 'rows' in table and isinstance(table['rows'], list):
                            # Standard format with rows
                            df = pd.DataFrame(table['rows'])
                            filename = f"page_{page_num}_table_{table_idx + 1}.csv"
                            output_path = output_dir / filename
                            df.to_csv(output_path, index=False)
                            logger.info(f"✅ Saved table: {output_path}")
                            tables_found += 1
                        
                        elif 'data' in table:
                            # Alternative format with data
                            df = pd.DataFrame(table['data'])
                            filename = f"page_{page_num}_table_{table_idx + 1}.csv"
                            output_path = output_dir / filename
                            df.to_csv(output_path, index=False)
                            logger.info(f"✅ Saved table: {output_path}")
                            tables_found += 1
                    
                    elif isinstance(table, list):
                        # Table as list of lists
                        df = pd.DataFrame(table)
                        filename = f"page_{page_num}_table_{table_idx + 1}.csv"
                        output_path = output_dir / filename
                        df.to_csv(output_path, index=False)
                        logger.info(f"✅ Saved table: {output_path}")
                        tables_found += 1
                
                except Exception as e:
                    logger.error(f"❌ Failed to save table {table_idx} on page {page_num}: {e}")
        
        if tables_found == 0:
            logger.info("ℹ️ No tables found or extracted")
        else:
            logger.info(f"✅ Extracted {tables_found} tables total")
