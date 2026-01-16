#!/usr/bin/env python3
"""
Simple PDF extraction using LlamaParse - avoids complex imports
"""
import os
import sys
from pathlib import Path
import json
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def extract_pdf_simple(pdf_path: str, base_output_dir: Path):
    """Extract PDF using direct LlamaParse calls - avoid complex imports"""
    load_dotenv()

    # Get API key
    api_key = os.getenv('LLAMA_CLOUD_API_KEY')
    if not api_key or api_key == 'your_api_key_here':
        logger.error("❌ No valid LlamaParse API key found")
        return False

    file_name = Path(pdf_path).stem
    logger.info(f"🔄 Processing PDF: {file_name}")

    # Create separate output directory for this PDF
    output_dir = base_output_dir / file_name
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Import here to avoid module-level issues
        from llama_cloud_services import LlamaParse

        # Create parser
        parser = LlamaParse(
            api_key=api_key,
            result_type="markdown",
            num_workers=1,
            verbose=True,
            language="en",
            do_not_cache=True
        )

        # Parse PDF
        result = parser.parse(pdf_path)
        logger.info("✅ PDF parsed successfully")

        # Get markdown content
        try:
            markdown_content = result.get_markdown()
            if markdown_content:
                md_file = output_dir / f"{file_name}.md"
                with open(md_file, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)
                logger.info(f"✅ Saved Markdown: {md_file}")
        except Exception as e:
            logger.warning(f"⚠️ Could not extract markdown: {e}")

        # Get JSON data
        try:
            json_data = result.get_json()
            if json_data:
                json_file = output_dir / f"{file_name}.json"
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, ensure_ascii=False)
                logger.info(f"✅ Saved JSON: {json_file}")
        except Exception as e:
            logger.warning(f"⚠️ Could not extract JSON: {e}")

        # Check for images
        try:
            image_names = result.get_image_names()
            if image_names:
                logger.info(f"🖼️ Found {len(image_names)} images")
                # Save images to subdirectory
                images_dir = output_dir / "images"
                images_dir.mkdir(exist_ok=True)

                for img_name in image_names:
                    try:
                        result.save_image(img_name, str(images_dir))
                        logger.info(f"✅ Saved image: {img_name}")
                    except Exception as e:
                        logger.warning(f"⚠️ Could not save image {img_name}: {e}")
        except Exception as e:
            logger.debug(f"No images found or could not extract: {e}")

        logger.info(f"🎉 PDF processing completed for: {file_name}")
        return True

    except Exception as e:
        logger.error(f"❌ PDF processing failed for {file_name}: {e}")
        return False

def main():
    """Main function to process all PDFs in directory"""
    script_dir = Path(__file__).parent
    pdf_dir = script_dir / 'pdfs'  # PDFs are in pdfs/ folder
    output_dir = script_dir / 'output'

    logger.info(f"📁 PDF directory: {pdf_dir}")
    logger.info(f"📁 Base output directory: {output_dir}")

    # Find PDFs
    pdf_files = list(pdf_dir.glob('*.pdf'))
    if not pdf_files:
        logger.warning("No PDF files found in test/ directory!")
        return

    logger.info(f"Found {len(pdf_files)} PDF file(s)")

    # Process each PDF
    success_count = 0
    for pdf_file in pdf_files:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {pdf_file.name}")
        logger.info(f"{'='*60}")

        success = extract_pdf_simple(str(pdf_file), output_dir)
        if success:
            logger.info(f"✓ Successfully processed: {pdf_file.name}")
            success_count += 1
        else:
            logger.error(f"✗ Failed to process: {pdf_file.name}")

    logger.info(f"\n{'='*60}")
    logger.info(f"Processing completed: {success_count}/{len(pdf_files)} PDFs successful")
    logger.info(f"Check {output_dir} for individual results.")
    logger.info(f"{'='*60}")

if __name__ == '__main__':
    main()