"""
Phase 5: Video Captioning Service
Simple frame extraction and analysis using Google Gemini
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import cv2
import os
import logging
from typing import List, Dict, Optional
from PIL import Image
import google.generativeai as genai
from datetime import timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoCaptioner:
    """
    Video captioning service using frame extraction and Gemini Vision
    """
    
    def __init__(self):
        """Initialize Video Captioner with Google Gemini"""
        logger.info("Initializing VideoCaptioner...")
        
        self.api_key = os.getenv('GOOGLE_API_KEY')
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.use_api = True
            logger.info("✅ Google Gemini API initialized for video captioning")
        else:
            self.model = None
            self.use_api = False
            logger.warning("⚠️ GOOGLE_API_KEY not found. Video captioning requires API key.")
        
        logger.info("✅ VideoCaptioner ready")
    
    def extract_frames(
        self,
        video_path: str,
        num_frames: int = 5,
        method: str = 'uniform'
    ) -> List[Dict]:
        """
        Extract frames from video
        
        Args:
            video_path: Path to video file
            num_frames: Number of frames to extract
            method: 'uniform' (evenly spaced) or 'keyframes' (scene changes)
            
        Returns:
            List of dicts with frame data and timestamps
        """
        try:
            logger.info(f"Extracting {num_frames} frames from video...")
            
            # Open video
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                raise ValueError("Could not open video file")
            
            # Get video properties
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = total_frames / fps
            
            logger.info(f"Video: {total_frames} frames, {fps:.2f} FPS, {duration:.2f}s")
            
            frames = []
            
            if method == 'uniform':
                # Extract evenly spaced frames
                frame_indices = [int(i * total_frames / num_frames) for i in range(num_frames)]
                
                for idx, frame_num in enumerate(frame_indices):
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                    ret, frame = cap.read()
                    
                    if ret:
                        # Convert BGR to RGB
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        
                        # Convert to PIL Image
                        pil_image = Image.fromarray(frame_rgb)
                        
                        # Calculate timestamp
                        timestamp = frame_num / fps
                        
                        frames.append({
                            'frame_number': frame_num,
                            'timestamp': timestamp,
                            'timestamp_str': str(timedelta(seconds=int(timestamp))),
                            'image': pil_image
                        })
                        
                        logger.info(f"Extracted frame {idx + 1}/{num_frames} at {timestamp:.2f}s")
            
            cap.release()
            
            logger.info(f"✅ Extracted {len(frames)} frames successfully")
            return frames
            
        except Exception as e:
            logger.error(f"Error extracting frames: {e}")
            raise
    
    def analyze_frame(self, frame_image: Image.Image, context: str = "") -> str:
        """
        Analyze a single frame with Gemini
        
        Args:
            frame_image: PIL Image of the frame
            context: Optional context about the video
            
        Returns:
            Description of the frame
        """
        if not self.use_api:
            return "API key not configured"
        
        try:
            prompt = f"""Describe this video frame in 1-2 sentences.
Focus on:
- Main subjects/objects
- Actions or activities
- Setting/environment
- Notable details

{f'Context: {context}' if context else ''}

Be concise and descriptive."""

            response = self.model.generate_content([prompt, frame_image])
            description = response.text.strip()
            
            return description
            
        except Exception as e:
            logger.error(f"Error analyzing frame: {e}")
            return f"Error: {str(e)}"
    
    def generate_video_caption(
        self,
        video_path: str,
        num_frames: int = 5,
        caption_style: str = 'summary'
    ) -> Dict:
        """
        Generate caption for entire video
        
        Args:
            video_path: Path to video file
            num_frames: Number of frames to analyze
            caption_style: 'summary', 'detailed', or 'social'
            
        Returns:
            Dictionary with captions and frame descriptions
        """
        if not self.use_api:
            return {
                'success': False,
                'error': 'GOOGLE_API_KEY not configured'
            }
        
        try:
            # Extract frames
            frames = self.extract_frames(video_path, num_frames)
            
            if not frames:
                return {
                    'success': False,
                    'error': 'No frames extracted from video'
                }
            
            # Analyze each frame (internal only)
            frame_descriptions = []
            for frame_data in frames:
                description = self.analyze_frame(frame_data['image'])
                frame_descriptions.append({
                    'timestamp': frame_data['timestamp_str'],
                    'timestamp_seconds': frame_data['timestamp'],
                    'description': description
                })
            
            # Generate overall caption based on frame descriptions
            overall_caption = self._generate_overall_caption(
                frame_descriptions,
                caption_style
            )
            
            return {
                'success': True,
                'caption': overall_caption,
                'caption_style': caption_style,
                'num_frames_analyzed': len(frames)
            }
            
        except Exception as e:
            logger.error(f"Error generating video caption: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_overall_caption(
        self,
        frame_descriptions: List[Dict],
        style: str
    ) -> str:
        """
        Generate overall video caption from frame descriptions
        
        Args:
            frame_descriptions: List of frame descriptions with timestamps
            style: Caption style
            
        Returns:
            Overall video caption
        """
        try:
            # Combine frame descriptions
            descriptions_text = "\n".join([
                f"At {fd['timestamp']}: {fd['description']}"
                for fd in frame_descriptions
            ])
            
            if style == 'summary':
                prompt = f"""Based on these video frame descriptions, write a brief 2-3 sentence summary of the video:

{descriptions_text}

Summary:"""
            
            elif style == 'detailed':
                prompt = f"""Based on these video frame descriptions, write a detailed paragraph describing the video:

{descriptions_text}

Detailed description:"""
            
            elif style == 'social':
                prompt = f"""Based on these video frame descriptions, write an engaging Instagram/social media caption (20-50 words):

{descriptions_text}

Include relevant emojis and make it catchy.

Caption:"""
            
            else:
                # Default to summary
                return self._generate_overall_caption(frame_descriptions, 'summary')
            
            response = self.model.generate_content(prompt)
            caption = response.text.strip()
            
            return caption
            
        except Exception as e:
            logger.error(f"Error generating overall caption: {e}")
            return "Unable to generate overall caption"


# Test function
if __name__ == "__main__":
    logger.info("Testing VideoCaptioner...")
    
    try:
        captioner = VideoCaptioner()
        logger.info(f"API available: {captioner.use_api}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
