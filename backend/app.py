"""
Main Flask application for Multi-Feature Captioning System
"""
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from pathlib import Path

# Import services
from services.instagram_caption_gemini import InstagramCaptionerGemini
from services.text_to_speech import TextToSpeechService
from services.video_caption import VideoCaptioner
from services.surveillance_caption import SurveillanceCaptioner
from services.medical_caption import MedicalCaptioner
from utils.image_utils import load_image, validate_image, base64_to_image

app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = Path(__file__).parent / 'uploads'
app.config['OUTPUT_FOLDER'] = Path(__file__).parent / 'outputs'

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Initialize services
print("🔄 Initializing Instagram Captioning with Gemini...")
instagram_captioner = InstagramCaptionerGemini()
print("✅ Instagram Captioner ready!")

print("🔄 Initializing Text-to-Speech...")
tts_service = TextToSpeechService()
print("✅ Text-to-Speech ready!")

print("🔄 Initializing Video Captioner...")
video_captioner = VideoCaptioner()
print("✅ Video Captioner ready!")

print("🔄 Initializing Surveillance Captioner...")
surveillance_captioner = SurveillanceCaptioner()
print("✅ Surveillance Captioner ready!")

print("🔄 Initializing Medical Captioner...")
medical_captioner = MedicalCaptioner()
print("✅ Medical Captioner ready!")
print("⚠️  EDUCATIONAL USE ONLY - NOT FOR DIAGNOSIS")


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Multi-Feature Captioning System API',
        'features': {
            'instagram_caption': True,  # Phase 1
            'tts': True,  # Phase 2
            'video_caption': True,  # Phase 5
            'surveillance_caption': True,  # Phase 6
            'medical_caption': True  # Phase 7
        }
    }), 200


# Phase 1: Instagram Captioning
@app.route('/api/caption/instagram', methods=['POST'])
def instagram_caption():
    """Generate Instagram-style captions with tone control"""
    try:
        # Get request data
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400
        
        # Extract parameters
        image_data = data['image']  # Base64 encoded image
        tone = data.get('tone', 'casual')
        add_hashtags = data.get('add_hashtags', True)
        add_emojis = data.get('add_emojis', True)
        generate_all_tones = data.get('generate_all_tones', False)
        
        # Load and validate image
        image = base64_to_image(image_data)
        validate_image(image)
        
        # Generate caption(s)
        if generate_all_tones:
            # Generate captions in all tones
            results = instagram_captioner.generate_all_tones(
                image=image,
                add_hashtags=add_hashtags,
                add_emojis=add_emojis
            )
            return jsonify({
                'success': True,
                'captions': results,
                'available_tones': instagram_captioner.list_available_tones()
            })
        else:
            # Generate captions
            result = instagram_captioner.generate_caption(
                image=image,
                tone=tone,
                add_hashtags=add_hashtags,
                add_emojis=add_emojis
            )
            
            if not result['success']:
                return jsonify(result), 500
            
            return jsonify({
                'success': True,
                'captions': result['captions'],
                'tone': result['tone'],
                'count': result['count'],
                'metadata': {
                    'has_hashtags': result['has_hashtags'],
                    'has_emojis': result['has_emojis']
                }
            })
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


@app.route('/api/caption/instagram/tones', methods=['GET'])
def get_available_tones():
    """Get list of available tones with info"""
    tones = instagram_captioner.list_available_tones()
    tone_info = {tone: instagram_captioner.get_tone_info(tone) for tone in tones}
    
    return jsonify({
        'tones': tones,
        'tone_info': tone_info
    })


@app.route('/api/caption/instagram/describe', methods=['POST'])
def describe_image():
    """Generate a description of the image"""
    try:
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400
        
        image_data = data['image']
        image = base64_to_image(image_data)
        validate_image(image)
        
        description = instagram_captioner.generate_image_description(image)
        
        return jsonify({
            'success': True,
            'description': description
        })
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


# Phase 2: Text-to-Speech (implemented below)


# Phase 3: Interactive Editing (REMOVED - Feature not in use)


# Phase 4: Emotion-Aware Captioning
@app.route('/api/caption/emotion', methods=['POST'])
def emotion_caption_endpoint():
    """
    Generate emotion-aware caption
    
    Request body:
    {
        "image": "base64_encoded_image",
        "image_description": "Base image description",
        "tone": "casual" (optional),
        "add_hashtags": true (optional),
        "add_emojis": true (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'image' not in data or 'image_description' not in data:
            return jsonify({'error': 'Missing image or image_description parameter'}), 400
        
        # Convert base64 to PIL Image
        image = base64_to_image(data['image'])
        image_description = data['image_description']
        tone = data.get('tone', 'casual')
        add_hashtags = data.get('add_hashtags', True)
        add_emojis = data.get('add_emojis', True)
        
        result = emotion_captioner.generate_caption_with_emotion_detection(
            image=image,
            image_description=image_description,
            tone=tone,
            add_hashtags=add_hashtags,
            add_emojis=add_emojis
        )
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/emotion/detect', methods=['POST'])
def detect_emotion_endpoint():
    """
    Detect emotions in an image
    
    Request body:
    {
        "image": "base64_encoded_image"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({'error': 'Missing image parameter'}), 400
        
        image = base64_to_image(data['image'])
        result = emotion_captioner.detect_emotions(image)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/emotion/list', methods=['GET'])
def list_emotions():
    """Get list of supported emotions"""
    try:
        emotions = emotion_captioner.list_supported_emotions()
        return jsonify({'emotions': emotions}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Phase 6: Surveillance Captioning
@app.route('/api/caption/surveillance', methods=['POST'])
def surveillance_caption_endpoint():
    """
    Phase 6: Generate time-stamped surveillance report
    
    Request body:
    {
        "video": file upload,
        "interval_seconds": 10 (optional),
        "focus": "general" | "people" | "vehicles" | "objects" (optional),
        "skip_idle": true (optional)
    }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Received surveillance caption request")
        
        # Check if file upload
        if 'video' in request.files:
            video_file = request.files['video']
            
            if video_file.filename == '':
                return jsonify({'error': 'No video file selected'}), 400
            
            logger.info(f"Processing surveillance video: {video_file.filename}")
            
            # Save uploaded video
            import uuid
            filename = f"{uuid.uuid4()}_{video_file.filename}"
            video_path = app.config['UPLOAD_FOLDER'] / filename
            video_file.save(video_path)
            
            logger.info(f"Video saved to: {video_path}")
            
        else:
            return jsonify({'error': 'No video file provided'}), 400
        
        # Get parameters
        data = request.form if request.files else request.get_json()
        interval_seconds = int(data.get('interval_seconds', 10))
        focus = data.get('focus', 'general')
        skip_idle = data.get('skip_idle', 'true').lower() == 'true'
        
        logger.info(f"Parameters: interval={interval_seconds}s, focus={focus}, skip_idle={skip_idle}")
        
        # Validate parameters
        if interval_seconds < 5 or interval_seconds > 60:
            return jsonify({'error': 'interval_seconds must be between 5 and 60'}), 400
        
        if focus not in ['general', 'people', 'vehicles', 'objects']:
            return jsonify({'error': 'Invalid focus parameter'}), 400
        
        # Generate surveillance report
        logger.info("Starting surveillance analysis...")
        result = surveillance_captioner.generate_surveillance_report(
            video_path=str(video_path),
            interval_seconds=interval_seconds,
            focus=focus,
            skip_idle=skip_idle
        )
        
        logger.info(f"Surveillance analysis complete: success={result.get('success')}")
        
        # Clean up uploaded file
        if video_path.exists():
            os.remove(video_path)
            logger.info("Cleaned up temporary video file")
        
        if result['success']:
            return jsonify(result), 200
        else:
            logger.error(f"Surveillance analysis failed: {result.get('error')}")
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Surveillance caption error: {str(e)}", exc_info=True)
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


# Phase 7: Medical Image Captioning
@app.route('/api/caption/medical', methods=['POST'])
def medical_caption_endpoint():
    """
    Phase 7: Generate descriptive medical image analysis
    
    ⚠️ EDUCATIONAL USE ONLY - NOT FOR DIAGNOSIS
    
    Request body:
    {
        "image": "base64_encoded_image",
        "format": "brief" | "standard" | "detailed" | "educational" (optional),
        "modality": "x-ray" | "ct" | "mri" | "ultrasound" | "other" (optional),
        "region": "chest" | "abdomen" | "brain" | "spine" | "extremities" | "other" (optional)
    }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Received medical image caption request")
        logger.warning("⚠️ EDUCATIONAL USE ONLY - NOT FOR DIAGNOSIS")
        
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({'error': 'Missing image data'}), 400
        
        # Get parameters
        format_type = data.get('format', 'standard')
        modality = data.get('modality', None)
        region = data.get('region', None)
        
        # Validate format
        if format_type not in ['brief', 'standard', 'detailed', 'educational']:
            return jsonify({'error': 'Invalid format type'}), 400
        
        # Load image
        try:
            image = base64_to_image(data['image'])
        except Exception as e:
            return jsonify({'error': f'Invalid image data: {str(e)}'}), 400
        
        # Generate description
        logger.info(f"Generating medical description: format={format_type}, modality={modality}, region={region}")
        result = medical_captioner.generate_description(
            image=image,
            format_type=format_type,
            modality=modality,
            region=region
        )
        
        if result['success']:
            logger.info("Medical description generated successfully")
            return jsonify(result), 200
        else:
            logger.error(f"Medical description failed: {result.get('error')}")
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Medical caption error: {str(e)}", exc_info=True)
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


@app.route('/api/tts/convert', methods=['POST'])
def text_to_speech():
    """
    Phase 2: Convert text to speech
    
    Request body:
    {
        "text": "Text to convert",
        "language": "en" (optional),
        "slow": false (optional),
        "remove_hashtags": true (optional),
        "remove_emojis": true (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Missing text parameter'}), 400
        
        text = data['text']
        language = data.get('language', 'en')
        slow = data.get('slow', False)
        remove_hashtags = data.get('remove_hashtags', True)
        remove_emojis = data.get('remove_emojis', True)
        
        # Convert caption to speech
        result = tts_service.caption_to_speech(
            caption=text,
            remove_hashtags=remove_hashtags,
            remove_emojis=remove_emojis,
            language=language
        )
        
        if result['success']:
            # Save audio to file
            import base64
            import hashlib
            from datetime import datetime
            
            # Create unique filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            filename = f"tts_{timestamp}_{text_hash}.mp3"
            filepath = app.config['OUTPUT_FOLDER'] / filename
            
            # Decode base64 and save
            audio_data = base64.b64decode(result['audio'])
            with open(filepath, 'wb') as f:
                f.write(audio_data)
            
            # Return URL instead of base64
            return jsonify({
                'success': True,
                'audio_url': f'/outputs/{filename}',
                'format': result['format'],
                'language': result['language'],
                'text': result['text'],
                'duration_estimate': result['duration_estimate']
            }), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tts/languages', methods=['GET'])
def get_tts_languages():
    """Get list of supported TTS languages"""
    try:
        languages = tts_service.get_supported_languages()
        return jsonify({'languages': languages}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/outputs/<path:filename>', methods=['GET'])
def serve_audio(filename):
    """Serve audio files from outputs folder"""
    try:
        file_path = app.config['OUTPUT_FOLDER'] / filename
        if file_path.exists():
            return send_file(file_path, mimetype='audio/mpeg')
        else:
            return jsonify({'error': 'Audio file not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/caption/video', methods=['POST'])
def video_caption():
    """
    Phase 5: Generate captions for video
    
    Request body:
    {
        "video": "base64_encoded_video" or file upload,
        "num_frames": 5 (optional),
        "caption_style": "summary" | "detailed" | "social" (optional)
    }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Received video caption request")
        
        # Check if file upload or base64
        if 'video' in request.files:
            video_file = request.files['video']
            
            if video_file.filename == '':
                return jsonify({'error': 'No video file selected'}), 400
            
            logger.info(f"Processing video: {video_file.filename}")
            
            # Save uploaded video
            import uuid
            filename = f"{uuid.uuid4()}_{video_file.filename}"
            video_path = app.config['UPLOAD_FOLDER'] / filename
            video_file.save(video_path)
            
            logger.info(f"Video saved to: {video_path}")
            
        else:
            return jsonify({'error': 'No video file provided'}), 400
        
        # Get parameters
        data = request.form if request.files else request.get_json()
        num_frames = int(data.get('num_frames', 5))
        caption_style = data.get('caption_style', 'summary')
        
        logger.info(f"Parameters: frames={num_frames}, style={caption_style}")
        
        # Validate parameters
        if num_frames < 1 or num_frames > 20:
            return jsonify({'error': 'num_frames must be between 1 and 20'}), 400
        
        if caption_style not in ['summary', 'detailed', 'social']:
            return jsonify({'error': 'Invalid caption_style'}), 400
        
        # Generate caption
        logger.info("Starting video caption generation...")
        result = video_captioner.generate_video_caption(
            video_path=str(video_path),
            num_frames=num_frames,
            caption_style=caption_style
        )
        
        logger.info(f"Caption generation complete: success={result.get('success')}")
        
        # Clean up uploaded file
        if video_path.exists():
            os.remove(video_path)
            logger.info("Cleaned up temporary video file")
        
        if result['success']:
            return jsonify(result), 200
        else:
            logger.error(f"Caption generation failed: {result.get('error')}")
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Video caption error: {str(e)}", exc_info=True)
        return jsonify({'error': f'Internal error: {str(e)}'}), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors"""
    return jsonify({'error': 'File too large. Maximum size is 100MB'}), 413


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors"""
    return jsonify({'error': 'Internal server error', 'message': str(error)}), 500


if __name__ == '__main__':
    print("🚀 Starting Multi-Feature Captioning System...")
    print("📍 Server running at http://localhost:5000")
    print("📊 Health check: http://localhost:5000/health")
    app.run(debug=True, host='0.0.0.0', port=5000)
