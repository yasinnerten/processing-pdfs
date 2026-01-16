#!/usr/bin/env python3
import fitz
from pathlib import Path
import logging
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ImageExtractor:
    """Extract images from PDF using PyMuPDF (fitz)"""

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path

    def extract_images(self, output_dir: Path, resize_factor: float = 1.0) -> List[Dict[str, Any]]:
        """Extract images from all pages"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        doc = fitz.open(self.pdf_path)
        images_data = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            image_list = page.get_images(full=True)
            
            if image_list:
                logger.info(f"Found {len(image_list)} image(s) on page {page_num + 1}")
            
            for img_index, img in enumerate(image_list, start=1):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                # Create filename
                filename = f"page_{page_num + 1}_img_{img_index}.{image_ext}"
                output_path = output_dir / filename
                
                # Save image
                with open(output_path, "wb") as f:
                    f.write(image_bytes)
                
                # Store image metadata
                images_data.append({
                    'page': page_num + 1,
                    'image_index': img_index,
                    'filename': filename,
                    'format': image_ext,
                    'width': base_image.get('width', 'unknown'),
                    'height': base_image.get('height', 'unknown'),
                    'size_bytes': len(image_bytes),
                    'output_path': str(output_path)
                })
                
                logger.info(f"Saved: {filename} ({len(image_bytes)} bytes)")
        
        doc.close()
        logger.info(f"Total images extracted: {len(images_data)}")
        
        return images_data

    def extract_pages_as_images(self, output_dir: Path, dpi: int = 150) -> List[str]:
        """Convert entire pages to images (useful for visual inspection)"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        doc = fitz.open(self.pdf_path)
        saved_files = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Render page as image
            pix = page.get_pixmap(matrix=fitz.Matrix(dpi/72, dpi/72))
            
            filename = f"page_{page_num + 1}_full.png"
            output_path = output_dir / filename
            pix.save(output_path)
            
            saved_files.append(str(output_path))
            logger.info(f"Saved page {page_num + 1} as image: {filename}")
        
        doc.close()
        
        return saved_files

    def save_metadata(self, images_data: List[Dict[str, Any]], output_dir: Path):
        """Save image metadata to JSON"""
        import json
        
        output_file = output_dir / "images_metadata.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(images_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved image metadata to {output_file}")
