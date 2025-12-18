"""
AI Image Generation for Story Scenes
Integrates with Hugging Face Stable Diffusion (FREE) to generate visuals
"""
import logging
import os
import base64
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional
import time

logger = logging.getLogger("backend.image_gen")

# Configuration
IMAGES_DIR = Path("static/story_images")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


class StoryImageGenerator:
    """Generates images for story scenes using Hugging Face Stable Diffusion (FREE)"""
    
    def __init__(self):
        self.api_key = os.getenv("HUGGINGFACE_API_KEY")  # Get from huggingface.co/settings/tokens
        if not self.api_key:
            logger.warning("HUGGINGFACE_API_KEY not set - trying without auth (may have rate limits)")
            self.enabled = True  # Still try to use it anonymously
        else:
            self.enabled = True
        
        # Using Black Forest Labs FLUX model (faster and more reliable)
        self.api_url = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
    
    def generate_scene_image(self, scene_description: str, story_theme: str) -> Optional[str]:
        """
        Generate an image for a story scene using Stable Diffusion
        
        Args:
            scene_description: The text content of the scene
            story_theme: Overall theme of the story for context
        
        Returns:
            Path to the generated image file, or None if generation failed
        """
        if not self.enabled:
            logger.warning("Image generation is disabled")
            return None
        
        try:
            # Create a compelling image prompt
            prompt = self._create_image_prompt(scene_description, story_theme)
            
            logger.info(f"Generating image with Stable Diffusion: {prompt[:100]}...")
            
            # Call Hugging Face Inference API
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json={
                    "inputs": prompt,
                    "parameters": {
                        "num_inference_steps": 30,  # Quality vs speed
                        "guidance_scale": 7.5,  # How closely to follow prompt
                    }
                },
                timeout=60
            )
            
            # Handle model loading (Hugging Face may need to load model first)
            if response.status_code == 503:
                logger.info("Model is loading, waiting 20 seconds...")
                time.sleep(20)
                # Retry
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json={"inputs": prompt},
                    timeout=60
                )
            
            if response.status_code != 200:
                logger.error(f"Hugging Face API error: {response.status_code} - {response.text}")
                return None
            
            # Save image
            image_path = self._save_image(response.content)
            
            logger.info(f"Successfully generated image: {image_path}")
            return image_path
            
        except Exception as e:
            logger.exception(f"Failed to generate image: {e}")
            return None
    
    def _create_image_prompt(self, scene_description: str, story_theme: str) -> str:
        """
        Create an optimized Stable Diffusion prompt
        """
        # Truncate scene if too long
        scene_snippet = scene_description[:300] if len(scene_description) > 300 else scene_description
        
        # Build structured prompt optimized for Stable Diffusion
        prompt = f"""
A cinematic, highly detailed digital art illustration for an adventure story.

Theme: {story_theme}

Scene: {scene_snippet}

Art style: fantasy concept art, dramatic lighting, rich colors, epic composition, detailed environment, professional quality, 4k, trending on artstation
"""
        
        # Stable Diffusion works best with prompts under 77 tokens
        # Simplify if needed
        if len(prompt) > 500:
            prompt = f"{scene_snippet}, fantasy art, dramatic lighting, highly detailed, cinematic"
        
        return prompt.strip()
    
    def _save_image(self, image_bytes: bytes) -> str:
        """Save image bytes to disk"""
        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"story_scene_{timestamp}.png"
        filepath = IMAGES_DIR / filename
        
        # Save to disk
        with open(filepath, "wb") as f:
            f.write(image_bytes)
        
        # Return relative path for web serving
        return f"/static/story_images/{filename}"
    
    def generate_title_card(self, story_title: str, theme: str) -> Optional[str]:
        """
        Generate a title card image for the story
        
        Args:
            story_title: The title of the story
            theme: Overall theme
        
        Returns:
            Path to generated title card image
        """
        if not self.enabled:
            return None
        
        try:
            # Create epic title card prompt
            prompt = f"""
Epic fantasy book cover artwork for a story titled '{story_title}'.

Theme: {theme}

Style: dramatic fantasy landscape, mysterious atmosphere, rich vibrant colors, cinematic composition, professional book cover art, highly detailed, beautiful lighting, no text, trending on artstation
"""

            logger.info(f"Generating title card for: {story_title}")
            
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json={"inputs": prompt.strip()},
                timeout=60
            )
            
            # Handle model loading
            if response.status_code == 503:
                logger.info("Model loading, waiting...")
                time.sleep(20)
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json={"inputs": prompt.strip()},
                    timeout=60
                )
            
            if response.status_code != 200:
                logger.error(f"Title card generation error: {response.text}")
                return None
            
            image_path = self._save_image(response.content)
            
            logger.info(f"Title card generated: {image_path}")
            return image_path
            
        except Exception as e:
            logger.exception(f"Failed to generate title card: {e}")
            return None


# Singleton instance
_image_generator = None

def get_image_generator() -> StoryImageGenerator:
    """Get or create the image generator singleton"""
    global _image_generator
    if _image_generator is None:
        _image_generator = StoryImageGenerator()
    return _image_generator
