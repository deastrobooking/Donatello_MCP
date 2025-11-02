"""
Image parser with OCR support
"""
from PIL import Image
import pytesseract
from typing import Dict, List, Optional
from pathlib import Path
import json


class ImageParser:
    """Parser for image files"""
    
    def __init__(self):
        """Initialize image parser"""
        pass
    
    def parse_image(
        self,
        image_path: str,
        extract_text: bool = True,
        resize_max: Optional[int] = None
    ) -> Dict:
        """
        Parse an image file (Parquet-compatible output)
        
        Args:
            image_path: Path to image file
            extract_text: Extract text using OCR
            resize_max: Maximum dimension for resizing (optimization)
            
        Returns:
            Dictionary containing parsed image data (flattened for Parquet)
        """
        try:
            img = Image.open(image_path)
            
            # Basic metadata
            data = {
                "id": f"image-{Path(image_path).stem}",
                "source": "image",
                "file_path": image_path,
                "format": img.format or "unknown",
                "mode": img.mode,
                "width": img.width,
                "height": img.height,
                "text": ""
            }
            
            # Resize if needed
            if resize_max and max(img.width, img.height) > resize_max:
                img.thumbnail((resize_max, resize_max), Image.Resampling.LANCZOS)
            
            # Extract text using OCR
            if extract_text:
                try:
                    text = pytesseract.image_to_string(img)
                    data["text"] = text.strip()
                except Exception as e:
                    print(f"OCR failed: {e}")
                    data["text"] = ""
            
            # Get image statistics (flattened)
            brightness_min = None
            brightness_max = None
            if img.mode in ['RGB', 'L']:
                try:
                    extrema = img.getextrema()
                    brightness_min = extrema[0] if isinstance(extrema[0], int) else extrema[0][0]
                    brightness_max = extrema[1] if isinstance(extrema[1], int) else extrema[1][1]
                except:
                    pass
            
            data["brightness_min"] = brightness_min
            data["brightness_max"] = brightness_max
            
            return data
            
        except Exception as e:
            raise Exception(f"Error parsing image {image_path}: {str(e)}")
    
    def batch_parse_images(
        self,
        image_paths: List[str],
        extract_text: bool = True
    ) -> List[Dict]:
        """
        Parse multiple images
        
        Args:
            image_paths: List of image file paths
            extract_text: Extract text using OCR
            
        Returns:
            List of parsed image data
        """
        results = []
        for image_path in image_paths:
            try:
                data = self.parse_image(image_path, extract_text)
                results.append(data)
            except Exception as e:
                print(f"Error parsing {image_path}: {e}")
                continue
        
        return results
