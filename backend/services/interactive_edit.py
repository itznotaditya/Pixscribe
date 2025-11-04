"""
Phase 3: Interactive Caption Editing Service
Edit and refine captions with AI assistance using Google Gemini
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import logging
import os
from dotenv import load_dotenv
import google.generativeai as genai
from typing import Optional, Dict, List

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InteractiveEditor:
    """
    Interactive caption editor using Google Gemini
    Allows users to refine captions with natural language instructions
    """
    
    EDIT_TYPES = {
        'shorten': 'Make the caption shorter and more concise',
        'lengthen': 'Make the caption longer with more details',
        'more_emojis': 'Add more relevant emojis',
        'less_emojis': 'Remove or reduce emojis',
        'more_hashtags': 'Add more relevant hashtags',
        'less_hashtags': 'Remove or reduce hashtags',
        'more_casual': 'Make the tone more casual and friendly',
        'more_formal': 'Make the tone more professional and formal',
        'more_funny': 'Make it funnier and more entertaining',
        'more_inspiring': 'Make it more motivational and inspiring',
        'remove_hashtags': 'Remove all hashtags',
        'remove_emojis': 'Remove all emojis',
        'add_cta': 'Add a call-to-action',
        'custom': 'Custom edit instruction'
    }
    
    def __init__(self):
        """Initialize Interactive Editor with Google Gemini"""
        logger.info("Initializing InteractiveEditor...")
        
        # Initialize Google Gemini
        self.api_key = os.getenv('GOOGLE_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.use_llm = True
            logger.info("✅ Google Gemini API initialized for interactive editing")
        else:
            self.model = None
            self.use_llm = False
            logger.warning("⚠️ GOOGLE_API_KEY not found. Interactive editing requires API key.")
        
        logger.info("✅ InteractiveEditor ready")
    
    def edit_caption(
        self,
        original_caption: str,
        instruction: str,
        edit_type: Optional[str] = 'custom'
    ) -> Dict[str, any]:
        """
        Edit caption based on user instruction
        
        Args:
            original_caption: Original caption text
            instruction: User's edit instruction
            edit_type: Type of edit (optional)
            
        Returns:
            Dictionary with edited caption and metadata
        """
        try:
            if not self.use_llm:
                return {
                    'success': False,
                    'error': 'GOOGLE_API_KEY not configured'
                }
            
            if not original_caption or not original_caption.strip():
                return {
                    'success': False,
                    'error': 'Original caption cannot be empty'
                }
            
            logger.info(f"Editing caption with instruction: {instruction[:50]}...")
            
            # Build edit prompt
            prompt = self._build_edit_prompt(original_caption, instruction, edit_type)
            
            # Call Google Gemini API
            response = self.model.generate_content(prompt)
            
            edited_caption = response.text.strip()
            edited_caption = edited_caption.strip('"').strip("'").strip('`')
            
            return {
                'success': True,
                'original': original_caption,
                'edited': edited_caption,
                'instruction': instruction,
                'edit_type': edit_type
            }
            
        except Exception as e:
            logger.error(f"Error editing caption: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def suggest_improvements(
        self,
        caption: str,
        context: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Suggest improvements for a caption
        
        Args:
            caption: Caption to analyze
            context: Optional context about the image
            
        Returns:
            Dictionary with suggestions
        """
        try:
            if not self.use_llm:
                return {
                    'success': False,
                    'error': 'GOOGLE_API_KEY not configured'
                }
            
            logger.info("Generating caption improvement suggestions...")
            
            prompt = f"""Analyze this Instagram caption and suggest 3-5 specific improvements:

Caption: "{caption}"
{f'Image context: {context}' if context else ''}

Provide suggestions in this format:
1. [Suggestion type]: [Specific improvement]
2. [Suggestion type]: [Specific improvement]
etc.

Focus on:
- Engagement (hooks, questions, CTAs)
- Clarity and readability
- Emoji and hashtag usage
- Tone and voice
- Length and structure

Be specific and actionable."""

            response = self.model.generate_content(prompt)
            
            suggestions_text = response.text.strip()
            
            # Parse suggestions
            suggestions = []
            for line in suggestions_text.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    suggestions.append(line.lstrip('0123456789.-) '))
            
            return {
                'success': True,
                'caption': caption,
                'suggestions': suggestions,
                'raw_suggestions': suggestions_text
            }
            
        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def batch_edit(
        self,
        captions: List[str],
        instruction: str
    ) -> Dict[str, any]:
        """
        Edit multiple captions with the same instruction
        
        Args:
            captions: List of captions to edit
            instruction: Edit instruction to apply to all
            
        Returns:
            Dictionary with edited captions
        """
        try:
            results = []
            for i, caption in enumerate(captions):
                logger.info(f"Editing caption {i+1}/{len(captions)}...")
                result = self.edit_caption(caption, instruction)
                results.append(result)
            
            return {
                'success': True,
                'results': results,
                'total': len(captions),
                'successful': sum(1 for r in results if r.get('success'))
            }
            
        except Exception as e:
            logger.error(f"Error in batch edit: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _build_edit_prompt(
        self,
        original_caption: str,
        instruction: str,
        edit_type: str
    ) -> str:
        """Build the edit prompt for Gemini"""
        
        # Get predefined instruction if available
        predefined_instruction = self.EDIT_TYPES.get(edit_type, '')
        
        prompt = f"""You are an expert Instagram caption editor. Edit the following caption based on the user's instruction.

ORIGINAL CAPTION:
"{original_caption}"

USER INSTRUCTION:
{instruction}

{f'EDIT TYPE: {predefined_instruction}' if predefined_instruction and edit_type != 'custom' else ''}

RULES:
1. Keep the core message and context
2. Maintain Instagram-appropriate style
3. Only make changes requested by the user
4. Preserve emojis and hashtags unless asked to change them
5. Output ONLY the edited caption, no explanations
6. Do NOT add quotes around the caption

EDITED CAPTION:"""

        return prompt
    
    def get_edit_types(self) -> Dict[str, str]:
        """Get available edit types"""
        return self.EDIT_TYPES


# Test function
if __name__ == "__main__":
    logger.info("Testing InteractiveEditor...")
    
    try:
        editor = InteractiveEditor()
        
        # Test caption editing
        test_caption = "Beach days with my best friend ☀️🌊\n\n#beach #sunset #vibes"
        test_instruction = "Make it shorter and remove one emoji"
        
        result = editor.edit_caption(test_caption, test_instruction)
        
        if result['success']:
            logger.info("✅ Edit test successful!")
            logger.info(f"Original: {result['original']}")
            logger.info(f"Edited: {result['edited']}")
        else:
            logger.error(f"❌ Edit test failed: {result['error']}")
        
        # Test suggestions
        result = editor.suggest_improvements(test_caption)
        
        if result['success']:
            logger.info("✅ Suggestions test successful!")
            logger.info(f"Suggestions: {result['suggestions']}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
