#!/usr/bin/env python3
"""
Test script to validate LlamaParse API connectivity and inspect response structure
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import logging

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_api_connectivity():
    """Test API connectivity and inspect response structure"""
    logger.info("🔍 Testing LlamaParse API connectivity...")
    
    # Load environment
    load_dotenv()
    
    # Check API key
    api_key = os.getenv('LLAMA_CLOUD_API_KEY')
    if not api_key:
        logger.error("❌ LLAMA_CLOUD_API_KEY not found in .env file")
        logger.info("Please add your API key to .env file:")
        logger.info("LLAMA_CLOUD_API_KEY=llx-your-api-key-here")
        return False
    
    if api_key == "your_api_key_here":
        logger.error("❌ Please update .env file with your actual API key")
        return False
    
    logger.info(f"✅ API key found: {api_key[:10]}...")
    
    try:
        # Import LlamaParse
        from llama_cloud_services import LlamaParse
        logger.info("✅ LlamaParse imported successfully")
        
        # Create parser
        parser = LlamaParse(
            api_key=api_key,
            result_type="markdown",
            num_workers=1,
            verbose=True,
            language="en",
            do_not_cache=True  # Don't cache for testing
        )
        logger.info("✅ LlamaParse parser created")
        
        # Find a test PDF (look in parent pdfs/ directory)
        pdf_dir = Path(__file__).parent.parent / 'pdfs'
        test_pdfs = list(pdf_dir.glob('*.pdf'))

        if not test_pdfs:
            logger.error("❌ No PDF files found in pdfs/ directory")
            logger.info("Please add a PDF file to the pdfs/ directory for testing")
            return False

        test_pdf = test_pdfs[0]
        logger.info(f"📄 Using test PDF: {test_pdf.name}")
        
        # Parse the PDF
        logger.info("🔄 Parsing PDF (this may take 30-60 seconds)...")
        result = parser.parse(str(test_pdf))
        
        logger.info("✅ PDF parsed successfully!")
        
        # Inspect result structure
        logger.info("🔍 Inspecting result structure...")
        logger.info(f"Result type: {type(result)}")
        logger.info(f"Result attributes: {dir(result)}")
        
        # Check for text attribute
        if hasattr(result, 'text'):
            text_length = len(result.text) if result.text else 0
            logger.info(f"✅ Text found: {text_length} characters")
            
            # Save a sample of the text
            if result.text:
                sample_file = Path(__file__).parent / 'output' / 'sample_text.txt'
                sample_file.parent.mkdir(exist_ok=True)
                sample_file.write_text(result.text[:1000] + '...' if len(result.text) > 1000 else result.text)
                logger.info(f"📝 Sample text saved to: {sample_file}")
        else:
            logger.warning("⚠️ No 'text' attribute found in result")
        
        # Check for other attributes
        for attr in ['pages', 'images', 'tables', 'metadata']:
            if hasattr(result, attr):
                value = getattr(result, attr)
                logger.info(f"✅ Found '{attr}': {type(value)} - {len(value) if hasattr(value, '__len__') else 'N/A'}")
            else:
                logger.info(f"ℹ️ No '{attr}' attribute found")
        
        # Save the full result as JSON for inspection
        import json
        result_file = Path(__file__).parent / 'output' / 'test_result.json'
        
        # Try to serialize result
        try:
            result_data = {
                'type': str(type(result)),
                'attributes': dir(result),
                'text': result.text if hasattr(result, 'text') else None,
                'has_pages': hasattr(result, 'pages'),
                'has_images': hasattr(result, 'images'),
                'has_tables': hasattr(result, 'tables')
            }
            
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📊 Result data saved to: {result_file}")
            
        except Exception as e:
            logger.warning(f"⚠️ Could not save result data: {e}")
        
        logger.info("🎉 API test completed successfully!")
        return True
        
    except ImportError as e:
        logger.error(f"❌ Import error: {e}")
        logger.error("Please ensure dependencies are installed: pip install -r requirements.txt")
        return False
        
    except Exception as e:
        logger.error(f"❌ API test failed: {e}")
        logger.error("Please check your API key and internet connection")
        return False

if __name__ == '__main__':
    success = test_api_connectivity()
    sys.exit(0 if success else 1)