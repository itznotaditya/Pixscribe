"""
Phase 2: Text-to-Speech Service
Converts captions to natural speech using gTTS
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from gtts import gTTS
import io
import base64
import logging
from typing import Optional, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextToSpeechService:
    """
    Text-to-Speech service using Google TTS
    Converts text captions to audio
    """
    
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'hi': 'Hindi',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh': 'Chinese'
    }
    
    def __init__(self):
        """Initialize TTS service"""
        logger.info("Initializing TextToSpeechService...")
        logger.info("✅ TextToSpeechService ready")
    
    def text_to_speech(
        self,
        text: str,
        language: str = 'en',
        slow: bool = False
    ) -> Dict[str, any]:
        """
        Convert text to speech
        
        Args:
            text: Text to convert
            language: Language code (default: 'en')
            slow: Speak slowly (default: False)
            
        Returns:
            Dictionary with audio data and metadata
        """
        try:
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")
            
            if language not in self.SUPPORTED_LANGUAGES:
                logger.warning(f"Unsupported language '{language}', defaulting to 'en'")
                language = 'en'
            
            logger.info(f"Converting text to speech: '{text[:50]}...' (lang: {language})")
            
            # Create TTS object
            tts = gTTS(text=text, lang=language, slow=slow)
            
            # Save to bytes buffer
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            # Convert to base64 for easy transmission
            audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
            
            return {
                'success': True,
                'audio': audio_base64,
                'format': 'mp3',
                'language': language,
                'text': text,
                'duration_estimate': len(text.split()) * 0.5  # Rough estimate: 0.5s per word
            }
            
        except Exception as e:
            logger.error(f"Error in text-to-speech conversion: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.SUPPORTED_LANGUAGES
    
    def caption_to_speech(
        self,
        caption: str,
        remove_hashtags: bool = True,
        remove_emojis: bool = True,
        language: str = 'en'
    ) -> Dict[str, any]:
        """
        Convert Instagram caption to speech with preprocessing
        
        Args:
            caption: Instagram caption text
            remove_hashtags: Remove hashtags before conversion
            remove_emojis: Remove emojis before conversion
            language: Language code
            
        Returns:
            Dictionary with audio data and metadata
        """
        try:
            # Preprocess caption
            processed_text = self._preprocess_caption(
                caption,
                remove_hashtags=remove_hashtags,
                remove_emojis=remove_emojis
            )
            
            if not processed_text:
                raise ValueError("Caption is empty after preprocessing")
            
            # Convert to speech
            return self.text_to_speech(processed_text, language=language)
            
        except Exception as e:
            logger.error(f"Error converting caption to speech: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _preprocess_caption(
        self,
        text: str,
        remove_hashtags: bool = True,
        remove_emojis: bool = True
    ) -> str:
        """
        Preprocess caption for better speech output
        
        Args:
            text: Original caption text
            remove_hashtags: Remove hashtags
            remove_emojis: Remove emojis
            
        Returns:
            Processed text
        """
        import re
        
        processed = text
        
        # Remove hashtags
        if remove_hashtags:
            processed = re.sub(r'#\w+', '', processed)
        
        # Remove emojis (basic removal)
        if remove_emojis:
            # Remove common emoji patterns
            emoji_pattern = re.compile(
                "["
                "\U0001F600-\U0001F64F"  # emoticons
                "\U0001F300-\U0001F5FF"  # symbols & pictographs
                "\U0001F680-\U0001F6FF"  # transport & map symbols
                "\U0001F1E0-\U0001F1FF"  # flags
                "\U00002702-\U000027B0"
                "\U000024C2-\U0001F251"
                "]+",
                flags=re.UNICODE
            )
            processed = emoji_pattern.sub('', processed)
        
        # Clean up extra whitespace
        processed = ' '.join(processed.split())
        
        return processed.strip()


# Test function
if __name__ == "__main__":
    logger.info("Testing TextToSpeechService...")
    
    try:
        tts_service = TextToSpeechService()
        
        # Test basic TTS
        result = tts_service.text_to_speech("Hello, this is a test of text to speech!")
        
        if result['success']:
            logger.info("✅ TTS test successful!")
            logger.info(f"Audio format: {result['format']}")
            logger.info(f"Estimated duration: {result['duration_estimate']}s")
        else:
            logger.error(f"❌ TTS test failed: {result['error']}")
        
        # Test caption preprocessing
        caption = "Beach days hit different ☀️ Living for these moments 🌊\n\n#beach #sunset #vibes"
        result = tts_service.caption_to_speech(caption)
        
        if result['success']:
            logger.info("✅ Caption TTS test successful!")
            logger.info(f"Processed text: {result['text']}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
