"""
Base captioner class using BLIP-2 as the backbone
This will be the foundation for all captioning features
"""
import torch
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration
from typing import Union, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseCaptioner:
    """
    Base captioning class using BLIP-2
    Provides core image-to-text functionality for all features
    """
    
    def __init__(
        self,
        model_name: str = "Salesforce/blip-image-captioning-base",
        device: Optional[str] = None
    ):
        """
        Initialize the base captioner
        
        Args:
            model_name: Hugging Face model identifier
            device: Device to run model on (cuda/cpu). Auto-detected if None
        """
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Initializing BaseCaptioner on {self.device}")
        
        try:
            # Load processor and model
            logger.info(f"Loading model: {model_name}")
            self.processor = BlipProcessor.from_pretrained(model_name)
            self.model = BlipForConditionalGeneration.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            self.model.to(self.device)
            self.model.eval()
            
            logger.info("✅ BaseCaptioner initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize BaseCaptioner: {e}")
            raise
    
    def generate_caption(
        self,
        image: Union[str, Image.Image],
        prompt: Optional[str] = None,
        max_length: int = 50,
        num_beams: int = 5,
        temperature: float = 1.0
    ) -> str:
        """
        Generate a caption for an image
        
        Args:
            image: Path to image or PIL Image object
            prompt: Optional text prompt to guide generation
            max_length: Maximum caption length
            num_beams: Number of beams for beam search
            temperature: Sampling temperature
            
        Returns:
            Generated caption string
        """
        try:
            # Load image if path provided
            if isinstance(image, str):
                image = Image.open(image).convert('RGB')
            elif not isinstance(image, Image.Image):
                raise ValueError("Image must be a file path or PIL Image")
            
            # Prepare inputs (BLIP doesn't use text prompts for unconditional captioning)
            inputs = self.processor(
                images=image,
                return_tensors="pt"
            ).to(self.device, dtype=torch.float16 if self.device == "cuda" else torch.float32)
            
            # Generate caption
            with torch.no_grad():
                generated_ids = self.model.generate(
                    **inputs,
                    max_length=max_length,
                    num_beams=num_beams,
                    temperature=temperature,
                    do_sample=False
                )
            
            # Decode caption
            caption = self.processor.batch_decode(
                generated_ids,
                skip_special_tokens=True
            )[0].strip()
            
            return caption
            
        except Exception as e:
            logger.error(f"Error generating caption: {e}")
            raise
    
    def generate_batch_captions(
        self,
        images: List[Union[str, Image.Image]],
        prompts: Optional[List[str]] = None,
        max_length: int = 50,
        num_beams: int = 5
    ) -> List[str]:
        """
        Generate captions for multiple images
        
        Args:
            images: List of image paths or PIL Images
            prompts: Optional list of prompts (one per image)
            max_length: Maximum caption length
            num_beams: Number of beams for beam search
            
        Returns:
            List of generated captions
        """
        captions = []
        
        for i, image in enumerate(images):
            prompt = prompts[i] if prompts and i < len(prompts) else None
            caption = self.generate_caption(
                image=image,
                prompt=prompt,
                max_length=max_length,
                num_beams=num_beams
            )
            captions.append(caption)
        
        return captions
    
    def get_image_features(self, image: Union[str, Image.Image]) -> torch.Tensor:
        """
        Extract image features (useful for CLIP scoring, similarity, etc.)
        
        Args:
            image: Path to image or PIL Image object
            
        Returns:
            Image feature tensor
        """
        try:
            # Load image if path provided
            if isinstance(image, str):
                image = Image.open(image).convert('RGB')
            
            # Process image
            inputs = self.processor(
                images=image,
                return_tensors="pt"
            ).to(self.device, dtype=torch.float16 if self.device == "cuda" else torch.float32)
            
            # Extract features
            with torch.no_grad():
                vision_outputs = self.model.vision_model(
                    pixel_values=inputs.pixel_values
                )
                image_features = vision_outputs.last_hidden_state
            
            return image_features
            
        except Exception as e:
            logger.error(f"Error extracting image features: {e}")
            raise
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'model'):
            del self.model
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
