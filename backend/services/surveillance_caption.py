"""
Phase 6: Surveillance Captioning Service
Time-stamped event detection and activity monitoring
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
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SurveillanceCaptioner:
    """
    Surveillance video captioning with time-stamped event detection
    """
    
    def __init__(self):
        """Initialize Surveillance Captioner with Google Gemini"""
        logger.info("Initializing SurveillanceCaptioner...")
        
        self.api_key = os.getenv('GOOGLE_API_KEY')
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
            self.use_api = True
            logger.info("✅ Google Gemini API initialized for surveillance")
        else:
            self.model = None
            self.use_api = False
            logger.warning("⚠️ GOOGLE_API_KEY not found. Surveillance captioning requires API key.")
        
        logger.info("✅ SurveillanceCaptioner ready")
    
    def extract_surveillance_frames(
        self,
        video_path: str,
        interval_seconds: int = 10,
        max_frames: int = 50
    ) -> List[Dict]:
        """
        Extract frames from surveillance video at regular intervals
        
        Args:
            video_path: Path to video file
            interval_seconds: Seconds between frames
            max_frames: Maximum number of frames to extract
            
        Returns:
            List of dicts with frame data and timestamps
        """
        try:
            logger.info(f"Extracting surveillance frames (interval: {interval_seconds}s)...")
            
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                raise ValueError("Could not open video file")
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps
            
            logger.info(f"Video: {duration:.1f}s, {fps:.1f} FPS")
            
            frames = []
            frame_interval = int(fps * interval_seconds)
            current_frame = 0
            
            while current_frame < total_frames and len(frames) < max_frames:
                cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
                ret, frame = cap.read()
                
                if ret:
                    # Convert BGR to RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_image = Image.fromarray(frame_rgb)
                    
                    # Calculate timestamp
                    timestamp_seconds = current_frame / fps
                    timestamp_str = str(timedelta(seconds=int(timestamp_seconds)))
                    
                    frames.append({
                        'frame_number': current_frame,
                        'timestamp_seconds': timestamp_seconds,
                        'timestamp': timestamp_str,
                        'image': pil_image
                    })
                    
                    logger.info(f"Extracted frame {len(frames)} at {timestamp_str}")
                
                current_frame += frame_interval
            
            cap.release()
            
            logger.info(f"✅ Extracted {len(frames)} frames")
            return frames
            
        except Exception as e:
            logger.error(f"Error extracting frames: {e}")
            raise
    
    def detect_motion(self, prev_frame: np.ndarray, curr_frame: np.ndarray) -> float:
        """
        Detect motion between two frames
        
        Args:
            prev_frame: Previous frame (numpy array)
            curr_frame: Current frame (numpy array)
            
        Returns:
            Motion score (0-1, higher = more motion)
        """
        try:
            # Convert to grayscale
            prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_RGB2GRAY)
            curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_RGB2GRAY)
            
            # Calculate absolute difference
            diff = cv2.absdiff(prev_gray, curr_gray)
            
            # Threshold and count changed pixels
            _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
            motion_pixels = cv2.countNonZero(thresh)
            total_pixels = thresh.shape[0] * thresh.shape[1]
            
            motion_score = motion_pixels / total_pixels
            return motion_score
            
        except Exception as e:
            logger.error(f"Error detecting motion: {e}")
            return 0.0
    
    def analyze_surveillance_frame(
        self,
        frame_image: Image.Image,
        timestamp: str,
        focus: str = 'general'
    ) -> Dict:
        """
        Analyze a surveillance frame and detect events
        
        Args:
            frame_image: PIL Image of the frame
            timestamp: Timestamp string
            focus: Analysis focus ('general', 'people', 'vehicles', 'objects')
            
        Returns:
            Event description with metadata
        """
        if not self.use_api:
            return {
                'timestamp': timestamp,
                'event': 'API key not configured',
                'category': 'error'
            }
        
        try:
            # Build prompt based on focus
            if focus == 'people':
                prompt = """Analyze this surveillance frame focusing on PEOPLE:
- How many people are visible?
- What are they doing?
- Where are they located?
- Any interactions?

Describe in 1-2 sentences. Be specific and factual."""

            elif focus == 'vehicles':
                prompt = """Analyze this surveillance frame focusing on VEHICLES:
- Any vehicles visible?
- Type of vehicle?
- What is it doing?
- Location?

Describe in 1-2 sentences. Be specific and factual."""

            elif focus == 'objects':
                prompt = """Analyze this surveillance frame focusing on OBJECTS:
- Any notable objects?
- Any objects left unattended?
- Any objects moved or missing?

Describe in 1-2 sentences. Be specific and factual."""

            else:  # general
                prompt = """Analyze this surveillance frame for security monitoring:
- What's happening in the scene?
- Any people, vehicles, or notable objects?
- Any activity or movement?
- Anything unusual, suspicious, or potentially threatening?
- Any signs of: theft, robbery, break-in, weapons, aggressive behavior, unauthorized access, or emergency situations?

Describe in 1-2 sentences. Be specific, factual, and flag any security concerns."""

            response = self.model.generate_content([prompt, frame_image])
            description = response.text.strip()
            
            # Categorize event
            category = self._categorize_event(description)
            
            return {
                'timestamp': timestamp,
                'event': description,
                'category': category
            }
            
        except Exception as e:
            logger.error(f"Error analyzing frame: {e}")
            return {
                'timestamp': timestamp,
                'event': f'Error: {str(e)}',
                'category': 'error'
            }
    
    def _categorize_event(self, description: str) -> str:
        """
        Categorize event based on description
        
        Args:
            description: Event description
            
        Returns:
            Category string
        """
        description_lower = description.lower()
        
        # Check for alerts - EXPANDED for security threats
        alert_keywords = [
            'unusual', 'suspicious', 'unattended', 'restricted', 'alert', 'warning',
            'robbery', 'theft', 'stealing', 'break', 'breaking', 'intruder', 'trespassing',
            'weapon', 'gun', 'knife', 'threatening', 'aggressive', 'fight', 'fighting',
            'vandalism', 'damage', 'forced', 'unauthorized', 'emergency', 'danger',
            'attack', 'assault', 'confrontation', 'struggle', 'fleeing', 'running away',
            'masked', 'covered face', 'hiding', 'lurking', 'suspicious behavior'
        ]
        if any(keyword in description_lower for keyword in alert_keywords):
            return 'alert'
        
        # Check for activity
        activity_keywords = ['person', 'people', 'walking', 'running', 'moving', 'vehicle', 'car']
        if any(keyword in description_lower for keyword in activity_keywords):
            return 'activity'
        
        # Check for idle/empty
        idle_keywords = ['empty', 'no', 'static', 'idle', 'nothing']
        if any(keyword in description_lower for keyword in idle_keywords):
            return 'idle'
        
        return 'general'
    
    def generate_surveillance_report(
        self,
        video_path: str,
        interval_seconds: int = 10,
        focus: str = 'general',
        skip_idle: bool = True
    ) -> Dict:
        """
        Generate surveillance report with time-stamped events
        
        Args:
            video_path: Path to video file
            interval_seconds: Seconds between frame analysis
            focus: Analysis focus
            skip_idle: Skip frames with no activity
            
        Returns:
            Dictionary with events and summary
        """
        if not self.use_api:
            return {
                'success': False,
                'error': 'GOOGLE_API_KEY not configured'
            }
        
        try:
            # Extract frames
            frames = self.extract_surveillance_frames(
                video_path,
                interval_seconds=interval_seconds,
                max_frames=50
            )
            
            if not frames:
                return {
                    'success': False,
                    'error': 'No frames extracted from video'
                }
            
            # Analyze each frame
            events = []
            for frame_data in frames:
                event = self.analyze_surveillance_frame(
                    frame_data['image'],
                    frame_data['timestamp'],
                    focus=focus
                )
                
                # Skip idle events if requested
                if skip_idle and event['category'] == 'idle':
                    continue
                
                events.append(event)
            
            # Generate summary
            summary = self._generate_summary(events)
            
            return {
                'success': True,
                'events': events,
                'summary': summary,
                'total_events': len(events),
                'interval_seconds': interval_seconds,
                'focus': focus
            }
            
        except Exception as e:
            logger.error(f"Error generating surveillance report: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_summary(self, events: List[Dict]) -> Dict:
        """
        Generate summary statistics from events
        
        Args:
            events: List of event dictionaries
            
        Returns:
            Summary dictionary
        """
        summary = {
            'total_events': len(events),
            'activity_events': 0,
            'alert_events': 0,
            'idle_events': 0,
            'general_events': 0
        }
        
        for event in events:
            category = event.get('category', 'general')
            if category == 'activity':
                summary['activity_events'] += 1
            elif category == 'alert':
                summary['alert_events'] += 1
            elif category == 'idle':
                summary['idle_events'] += 1
            else:
                summary['general_events'] += 1
        
        return summary


# Test function
if __name__ == "__main__":
    logger.info("Testing SurveillanceCaptioner...")
    
    try:
        captioner = SurveillanceCaptioner()
        logger.info(f"API available: {captioner.use_api}")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
