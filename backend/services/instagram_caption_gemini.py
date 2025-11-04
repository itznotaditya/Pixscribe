"""
Instagram Caption Generator using Google Gemini API
Generates captions in multiple tones for Instagram posts
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from PIL import Image
import logging
import os
from typing import Dict, List
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InstagramCaptionerGemini:
    """
    Instagram caption generator using Google Gemini API
    Generates captions in multiple tones
    """
    
    TONES = ['descriptive', 'funny', 'poetic', 'dramatic', 'concise']
    
    def __init__(self):
        """Initialize Gemini API"""
        logger.info("Initializing Instagram Captioner with Gemini...")
        
        self.api_key = os.getenv('GOOGLE_API_KEY')
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.use_api = True
            logger.info("✅ Google Gemini API initialized")
        else:
            self.model = None
            self.use_api = False
            logger.warning("⚠️ GOOGLE_API_KEY not found in .env file")
        
        logger.info("✅ InstagramCaptionerGemini ready")
    
    def generate_image_description(self, image: Image.Image) -> str:
        """
        Generate a basic description of the image
        
        Args:
            image: PIL Image object
            
        Returns:
            String description of the image
        """
        if not self.use_api:
            return "API key not configured"
        
        try:
            logger.info("Generating image description...")
            
            prompt = """Describe this image in 1-2 sentences. 
            Focus on the main subject, setting, mood, and key visual elements.
            Be descriptive but concise."""
            
            response = self.model.generate_content([prompt, image])
            description = response.text.strip()
            
            logger.info(f"Generated description: {description}")
            return description
            
        except Exception as e:
            logger.error(f"Error generating description: {e}")
            return f"Error: {str(e)}"
    
    def generate_caption(
        self,
        image: Image.Image,
        tone: str = 'descriptive',
        add_hashtags: bool = True,
        add_emojis: bool = True,
        count: int = 5
    ) -> Dict:
        """
        Generate Instagram captions in a specific tone
        
        Args:
            image: PIL Image object
            tone: Caption tone
            add_hashtags: Include hashtags
            add_emojis: Include emojis
            count: Number of captions to generate (default: 5)
            
        Returns:
            Dictionary with captions list and metadata
        """
        if not self.use_api:
            return {
                'success': False,
                'error': 'GOOGLE_API_KEY not configured'
            }
        
        try:
            # Validate tone
            if tone not in self.TONES:
                tone = 'descriptive'
            
            prompt = f"""
            
            Analyze this image and create {count} different Instagram captions with these specifications:

TONE: {tone.upper()}

Requirements:
1. Generate {count} DIFFERENT variations in {tone.lower()} tone
2. Make 3 captions short and punchy (20-70 characters)
3. Make 2 captions longer and more context-rich (60-100 characters with deeper observations)
4. Be creative and Instagram-ready

Format your response as a numbered list:
1. [First caption]
2. [Second caption]
3. [Third caption]
etc."""

            response = self.model.generate_content([prompt, image])
            text = response.text.strip()
            
            logger.info(f"Raw AI response: {text[:200]}...")  # Log first 200 chars
            
            # Parse the numbered list
            captions = []
            for line in text.split('\n'):
                line = line.strip()
                # Match lines starting with numbers (1., 2., etc.)
                if line and (line[0].isdigit() or line.startswith('-')):
                    # Remove the number prefix and clean up
                    caption = line.lstrip('0123456789.-) ').strip('"').strip("'").strip('`')
                    if caption:
                        captions.append(caption)
                        logger.info(f"Parsed caption {len(captions)}: {caption}")
            
            # If parsing failed, return the whole text as one caption
            if not captions:
                logger.warning("No captions parsed, using full text")
                captions = [text.strip('"').strip("'").strip('`')]
            
            logger.info(f"Total captions generated: {len(captions)}")
            
            return {
                'success': True,
                'captions': captions,
                'tone': tone,
                'count': len(captions),
                'has_hashtags': add_hashtags,
                'has_emojis': add_emojis
            }
            
        except Exception as e:
            logger.error(f"Error generating caption: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_all_tones(
        self,
        image: Image.Image,
        add_hashtags: bool = True,
        add_emojis: bool = True,
        tones: List[str] = None
    ) -> Dict:
        """
        Generate captions in all specified tones
        
        Args:
            image: PIL Image object
            add_hashtags: Include hashtags
            add_emojis: Include emojis
            tones: List of tones to generate (default: all 5 tones)
            
        Returns:
            Dictionary with captions for each tone
        """
        if tones is None:
            tones = ['descriptive', 'funny', 'poetic', 'dramatic', 'concise']
        
        logger.info(f"Generating captions for {len(tones)} tones...")
        
        results = {}
        
        for tone in tones:
            logger.info(f"Generating {tone} caption...")
            result = self.generate_caption(
                image=image,
                tone=tone,
                add_hashtags=add_hashtags,
                add_emojis=add_emojis
            )
            
            if result['success']:
                results[tone] = {
                    'caption': result['caption'],
                    'length': result['length']
                }
            else:
                results[tone] = {
                    'error': result.get('error', 'Failed to generate')
                }
        
        return results
    
    def list_available_tones(self) -> List[str]:
        """Get list of available tones"""
        return self.TONES
    
    def get_tone_info(self, tone: str) -> Dict:
        """Get information about a specific tone"""
        return {'tone': tone} if tone in self.TONES else {}


# Test function
if __name__ == "__main__":
    logger.info("Testing InstagramCaptionerGemini...")
    
    try:
        captioner = InstagramCaptionerGemini()
        logger.info(f"API available: {captioner.use_api}")
        logger.info(f"Available tones: {captioner.list_available_tones()}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
