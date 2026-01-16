#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path
from llamaparse_extractor import LlamaParseExtractor
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def main():
    # Initialize extractor
    extractor = LlamaParseExtractor()
    
    # Use relative paths from script directory
    script_dir = Path(__file__).parent
    pdf_dir = script_dir / 'pdfs'  # PDFs are in pdfs/ folder
    output_dir = script_dir / 'output'
    
    logger.info(f"📁 PDF directory: {pdf_dir}")
    logger.info(f"📁 Output directory: {output_dir}")
    
    # Find all PDFs
    pdf_files = list(pdf_dir.glob('*.pdf'))
    logger.info(f"Found {len(pdf_files)} PDF files")
    
    if not pdf_files:
        logger.warning("No PDF files found!")
        return
    
    # Parse PDFs
    for pdf_file in pdf_files:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {pdf_file.name}")
        logger.info(f"{'='*60}")
        
        result = extractor.parse_pdf(str(pdf_file))
        
        # Save results
        extractor.save_result(result, output_dir)
        
        if 'error' in result:
            logger.error(f"Failed to parse: {pdf_file.name}")
        else:
            logger.info(f"✓ Successfully processed: {pdf_file.name}")
    
    logger.info(f"\n{'='*60}")
    logger.info(f"All results saved to: {output_dir}")
    logger.info(f"{'='*60}")


if __name__ == '__main__':
    asyncio.run(main())
