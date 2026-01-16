#!/usr/bin/env python3
import argparse
from pathlib import Path
from llamaparse_extractor import LlamaParseExtractor
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Parse PDFs using LlamaParse')
    parser.add_argument('pdf_path', help='Path to PDF file or directory')
    parser.add_argument('--output', '-o', default='./output', help='Output directory')
    parser.add_argument('--preset', '-p', default='default',
                        choices=['default', 'fast', 'high_quality', 'invoice'],
                        help='Parsing preset')
    parser.add_argument('--api-key', '-k', help='LlamaParse API key (or set LLAMA_CLOUD_API_KEY env var)')
    
    args = parser.parse_args()
    
    # Initialize extractor
    extractor = LlamaParseExtractor(api_key=args.api_key)
    
    # Determine input files
    pdf_path = Path(args.pdf_path)
    
    if pdf_path.is_file() and pdf_path.suffix.lower() == '.pdf':
        pdf_files = [str(pdf_path)]
    elif pdf_path.is_dir():
        pdf_files = [str(f) for f in pdf_path.glob('*.pdf')]
        logger.info(f"Found {len(pdf_files)} PDF files in {pdf_path}")
    else:
        logger.error(f"Invalid path: {pdf_path}")
        return
    
    # Parse each PDF
    for pdf_file in pdf_files:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {pdf_file}")
        logger.info(f"{'='*60}")
        
        if args.preset == 'default':
            result = extractor.parse_pdf(pdf_file)
        else:
            result = extractor.parse_with_preset(pdf_file, preset=args.preset)
        
        # Save results
        output_dir = Path(args.output)
        extractor.save_result(result, output_dir)
        
        if 'error' in result:
            logger.error(f"Failed to parse: {pdf_file}")
        else:
            logger.info(f"✓ Successfully processed: {pdf_file}")
    
    logger.info(f"\n{'='*60}")
    logger.info(f"All results saved to: {args.output}")
    logger.info(f"{'='*60}")


if __name__ == '__main__':
    main()
