"""
Image utility functions for preprocessing and handling
"""
from PIL import Image
import io
import base64
from typing import Union, Tuple
import logging

logger = logging.getLogger(__name__)


def load_image(image_source: Union[str, bytes, Image.Image]) -> Image.Image:
    """
    Load image from various sources
    
    Args:
        image_source: File path, bytes, or PIL Image
        
    Returns:
        PIL Image object in RGB mode
    """
    try:
        if isinstance(image_source, Image.Image):
            return image_source.convert('RGB')
        elif isinstance(image_source, str):
            return Image.open(image_source).convert('RGB')
        elif isinstance(image_source, bytes):
            return Image.open(io.BytesIO(image_source)).convert('RGB')
        else:
            raise ValueError(f"Unsupported image source type: {type(image_source)}")
    except Exception as e:
        logger.error(f"Error loading image: {e}")
        raise


def resize_image(
    image: Image.Image,
    max_size: Tuple[int, int] = (1024, 1024),
    maintain_aspect: bool = True
) -> Image.Image:
    """
    Resize image to maximum dimensions
    
    Args:
        image: PIL Image
        max_size: Maximum (width, height)
        maintain_aspect: Whether to maintain aspect ratio
        
    Returns:
        Resized PIL Image
    """
    if maintain_aspect:
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        return image
    else:
        return image.resize(max_size, Image.Resampling.LANCZOS)


def image_to_base64(image: Image.Image, format: str = 'JPEG') -> str:
    """
    Convert PIL Image to base64 string
    
    Args:
        image: PIL Image
        format: Image format (JPEG, PNG, etc.)
        
    Returns:
        Base64 encoded string
    """
    buffered = io.BytesIO()
    image.save(buffered, format=format)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/{format.lower()};base64,{img_str}"


def base64_to_image(base64_string: str) -> Image.Image:
    """
    Convert base64 string to PIL Image
    
    Args:
        base64_string: Base64 encoded image string
        
    Returns:
        PIL Image object
    """
    # Remove data URL prefix if present
    if ',' in base64_string:
        base64_string = base64_string.split(',')[1]
    
    image_data = base64.b64decode(base64_string)
    return Image.open(io.BytesIO(image_data)).convert('RGB')


def validate_image(image: Image.Image, max_size_mb: float = 10.0) -> bool:
    """
    Validate image size and format
    
    Args:
        image: PIL Image
        max_size_mb: Maximum file size in MB
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    # Check dimensions
    width, height = image.size
    if width < 10 or height < 10:
        raise ValueError("Image too small (minimum 10x10 pixels)")
    
    if width > 4096 or height > 4096:
        raise ValueError("Image too large (maximum 4096x4096 pixels)")
    
    # Estimate file size
    buffered = io.BytesIO()
    image.save(buffered, format='JPEG')
    size_mb = len(buffered.getvalue()) / (1024 * 1024)
    
    if size_mb > max_size_mb:
        raise ValueError(f"Image file size ({size_mb:.2f}MB) exceeds maximum ({max_size_mb}MB)")
    
    return True
