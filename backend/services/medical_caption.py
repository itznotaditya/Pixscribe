"""
Phase 7: Medical Image Captioning Service
Descriptive medical image analysis for educational purposes only

⚠️ DISCLAIMER: This is a research prototype for educational purposes only.
NOT intended for medical diagnosis. Always consult qualified medical professionals.
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import os
import logging
from typing import Dict, Optional
from PIL import Image
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MedicalCaptioner:
    """
    Medical image captioning service for educational/research purposes
    Provides descriptive analysis WITHOUT diagnostic conclusions
    """
    
    # Supported modalities
    MODALITIES = [
        'x-ray',
        'ct',
        'mri',
        'ultrasound',
        'other'
    ]
    
    # Anatomical regions
    REGIONS = [
        'chest',
        'abdomen',
        'brain',
        'spine',
        'extremities',
        'other'
    ]
    
    # Description formats
    FORMATS = [
        'brief',      # One sentence
        'standard',   # Paragraph
        'detailed',   # Structured report
        'educational' # Teaching format
    ]
    
    DISCLAIMER = """
⚠️ DISCLAIMER: This is a descriptive analysis for educational and research purposes only.
NOT intended for medical diagnosis or clinical decision-making.
Always consult qualified medical professionals for clinical interpretation.
"""
    
    def __init__(self):
        """Initialize Medical Captioner with Google Gemini"""
        logger.info("Initializing MedicalCaptioner...")
        
        self.api_key = os.getenv('GOOGLE_API_KEY')
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
            self.use_api = True
            logger.info("✅ Google Gemini API initialized for medical imaging")
        else:
            self.model = None
            self.use_api = False
            logger.warning("⚠️ GOOGLE_API_KEY not found. Medical captioning requires API key.")
        
        logger.info("✅ MedicalCaptioner ready")
        logger.warning("⚠️ EDUCATIONAL USE ONLY - NOT FOR DIAGNOSIS")
    
    def detect_modality_and_region(self, image: Image.Image) -> Dict[str, str]:
        """
        Detect imaging modality and anatomical region
        
        Args:
            image: PIL Image object
            
        Returns:
            Dictionary with modality and region
        """
        if not self.use_api:
            return {
                'modality': 'unknown',
                'region': 'unknown'
            }
        
        try:
            prompt = """Analyze this medical image and identify:
1. Imaging modality (X-ray, CT, MRI, Ultrasound, or Other)
2. Anatomical region (Chest, Abdomen, Brain, Spine, Extremities, or Other)

Respond in this exact format:
MODALITY: [modality]
REGION: [region]

Be concise and specific."""

            response = self.model.generate_content([prompt, image])
            text = response.text.strip()
            
            # Parse response
            modality = 'other'
            region = 'other'
            
            for line in text.split('\n'):
                if 'MODALITY:' in line.upper():
                    mod = line.split(':', 1)[1].strip().lower()
                    if any(m in mod for m in self.MODALITIES):
                        modality = next(m for m in self.MODALITIES if m in mod)
                elif 'REGION:' in line.upper():
                    reg = line.split(':', 1)[1].strip().lower()
                    if any(r in reg for r in self.REGIONS):
                        region = next(r for r in self.REGIONS if r in reg)
            
            return {
                'modality': modality,
                'region': region
            }
            
        except Exception as e:
            logger.error(f"Error detecting modality/region: {e}")
            return {
                'modality': 'unknown',
                'region': 'unknown'
            }
    
    def generate_description(
        self,
        image: Image.Image,
        format_type: str = 'standard',
        modality: Optional[str] = None,
        region: Optional[str] = None
    ) -> Dict:
        """
        Generate descriptive medical image caption
        
        Args:
            image: PIL Image object
            format_type: Description format (brief, standard, detailed, educational)
            modality: Optional modality override
            region: Optional region override
            
        Returns:
            Dictionary with description and metadata
        """
        if not self.use_api:
            return {
                'success': False,
                'error': 'GOOGLE_API_KEY not configured'
            }
        
        try:
            # Auto-detect if not provided
            if not modality or not region:
                detected = self.detect_modality_and_region(image)
                modality = modality or detected['modality']
                region = region or detected['region']
            
            # Build prompt based on format
            if format_type == 'brief':
                prompt = f"""Provide a brief one-sentence description of this medical image.

Imaging modality: {modality}
Anatomical region: {region}

Focus on:
- What type of medical image this is
- What anatomical structures are visible
- General image quality

IMPORTANT: Provide DESCRIPTIVE observations only. NO diagnostic conclusions.
Keep it to ONE sentence."""

            elif format_type == 'detailed':
                prompt = f"""Generate a structured medical image report in this format:

MODALITY: {modality}
REGION: {region}
IMAGE QUALITY: [Describe quality, positioning, clarity]

VISIBLE STRUCTURES:
[List anatomical structures visible in the image]

OBSERVATIONS:
[Describe what is seen - DESCRIPTIVE only, NO diagnosis]

IMPORTANT: 
- Use professional medical terminology
- Be descriptive, NOT diagnostic
- Focus on what is VISIBLE, not what it might mean clinically"""

            elif format_type == 'educational':
                prompt = f"""Create an educational description of this medical image:

📚 EDUCATIONAL DESCRIPTION

Image Type: {modality} of {region}

What This Image Shows:
[Describe visible anatomy and structures]

Key Features:
• [Notable feature 1]
• [Notable feature 2]
• [Notable feature 3]

Teaching Points:
[Educational observations about the image]

IMPORTANT: Educational and descriptive only. NO diagnostic statements."""

            else:  # standard
                prompt = f"""Provide a standard descriptive analysis of this medical image.

Imaging modality: {modality}
Anatomical region: {region}

Include:
1. Brief description of the image type and view
2. Visible anatomical structures
3. General observations about image quality
4. Any notable features (descriptive only)

Write in professional medical language but be DESCRIPTIVE only.
NO diagnostic conclusions or clinical interpretations.
2-3 paragraphs."""

            response = self.model.generate_content([prompt, image])
            description = response.text.strip()
            
            return {
                'success': True,
                'description': description,
                'modality': modality,
                'region': region,
                'format': format_type,
                'disclaimer': self.DISCLAIMER
            }
            
        except Exception as e:
            logger.error(f"Error generating medical description: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_comparative_analysis(
        self,
        image1: Image.Image,
        image2: Image.Image,
        modality: str = 'x-ray'
    ) -> Dict:
        """
        Compare two medical images (e.g., before/after)
        
        Args:
            image1: First PIL Image
            image2: Second PIL Image
            modality: Imaging modality
            
        Returns:
            Dictionary with comparative description
        """
        if not self.use_api:
            return {
                'success': False,
                'error': 'GOOGLE_API_KEY not configured'
            }
        
        try:
            prompt = f"""Compare these two {modality} images and describe any notable differences.

Focus on:
- Changes in visible structures
- Differences in positioning or quality
- Notable variations between the images

IMPORTANT: 
- Provide DESCRIPTIVE observations only
- NO diagnostic conclusions
- Focus on what has CHANGED visually
- Use neutral, factual language

Format:
IMAGE 1: [Description]
IMAGE 2: [Description]
DIFFERENCES: [Notable changes observed]"""

            response = self.model.generate_content([prompt, image1, image2])
            description = response.text.strip()
            
            return {
                'success': True,
                'comparison': description,
                'modality': modality,
                'disclaimer': self.DISCLAIMER
            }
            
        except Exception as e:
            logger.error(f"Error in comparative analysis: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# Test function
if __name__ == "__main__":
    logger.info("Testing MedicalCaptioner...")
    logger.warning("⚠️ EDUCATIONAL USE ONLY - NOT FOR DIAGNOSIS")
    
    try:
        captioner = MedicalCaptioner()
        logger.info(f"API available: {captioner.use_api}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
