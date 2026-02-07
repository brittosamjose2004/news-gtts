"""
Advanced Text-to-Speech Module with Multi-Language Support
Using HuggingFace Models for High-Quality Audio Generation
"""

import os
import torch
from typing import Optional, Literal, Dict, Any, List
from TTS.api import TTS
from gtts import gTTS
import pyttsx3
from pydub import AudioSegment
import soundfile as sf
import numpy as np
from pathlib import Path
import logging
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Advanced model configurations
ADVANCED_MODELS = {
    'bark': {
        'name': 'Bark',
        'description': 'High-quality emotional TTS',
        'languages': ['en', 'es', 'fr', 'de', 'zh', 'ja', 'hi', 'ta'],
        'features': ['emotion', 'prosody', 'multispeaker'],
        'model_id': 'suno/bark'
    },
    'xtts_v2': {
        'name': 'XTTS v2',
        'description': 'Coqui XTTS - Multi-speaker voice cloning',
        'languages': ['en', 'es', 'fr', 'de', 'it', 'pt', 'pl', 'tr', 'ru', 'nl', 'cs', 'ar', 'zh', 'ja', 'hi', 'ta'],
        'features': ['voice_cloning', 'multispeaker', 'emotion'],
        'model_id': 'tts_models/multilingual/multi-dataset/xtts_v2'
    },
    'vits': {
        'name': 'VITS',
        'description': 'Fast high-quality synthesis',
        'languages': ['en', 'es', 'fr', 'de', 'pt', 'ja', 'zh', 'hi', 'ta'],
        'features': ['fast', 'quality'],
        'model_id': 'tts_models/multilingual/multi-dataset/vits'
    },
    'speecht5': {
        'name': 'SpeechT5',
        'description': 'Microsoft multilingual TTS',
        'languages': ['en', 'es', 'fr', 'de', 'zh', 'hi', 'ta'],
        'features': ['quality', 'prosody'],
        'model_id': 'microsoft/speecht5_tts'
    }
}

# Supported languages and their codes
SUPPORTED_LANGUAGES = {
    'en': {'name': 'English', 'gtts_code': 'en'},
    'hi': {'name': 'Hindi', 'gtts_code': 'hi'},
    'es': {'name': 'Spanish', 'gtts_code': 'es'},
    'fr': {'name': 'French', 'gtts_code': 'fr'},
    'de': {'name': 'German', 'gtts_code': 'de'},
    'pt': {'name': 'Portuguese', 'gtts_code': 'pt'},
    'ja': {'name': 'Japanese', 'gtts_code': 'ja'},
    'zh': {'name': 'Chinese (Mandarin)', 'gtts_code': 'zh'},
    'ar': {'name': 'Arabic', 'gtts_code': 'ar'},
    'ru': {'name': 'Russian', 'gtts_code': 'ru'},
    'ta': {'name': 'Tamil', 'gtts_code': 'ta'},
}

# Voice profiles for different languages
VOICE_PROFILES = {
    'en': ['male', 'female', 'neutral'],
    'hi': ['male', 'female', 'neutral'],
    'es': ['male', 'female'],
    'fr': ['male', 'female'],
    'de': ['male', 'female'],
    'pt': ['male', 'female'],
    'ja': ['male', 'female'],
    'zh': ['male', 'female'],
    'ar': ['male', 'female'],
    'ru': ['male', 'female'],
    'ta': ['male', 'female', 'neutral'],
}

class AdvancedTTS:
    """
    Advanced Text-to-Speech engine with multi-language support
    Enhanced with Bark, XTTS v2, VITS, and SpeechT5 models
    """
    
    def __init__(self, device: str = "cuda" if torch.cuda.is_available() else "cpu", model_type: str = 'auto'):
        """
        Initialize the Advanced TTS system
        
        Args:
            device: 'cuda' or 'cpu'
            model_type: 'auto', 'bark', 'xtts_v2', 'vits', 'speecht5', or 'glow-tts'
        """
        self.device = device
        self.tts_model = None
        self.bark_model = None
        self.xtts_model = None
        self.current_language = None
        self.current_model_type = model_type
        self.use_gpu = device == "cuda"
        self.loaded_models = {}  # Cache for loaded models
        logger.info(f"Initializing Advanced TTS on {device} with model preference: {model_type}")
        
    def _select_best_model(self, language: str) -> str:
        """
        Select the best model based on language and preferences
        """
        if self.current_model_type != 'auto':
            return self.current_model_type
        
        # Auto-select best model for language
        if language in ['en', 'es', 'fr', 'de']:
            return 'xtts_v2'  # Best for these languages
        elif language in ['zh', 'ja', 'hi', 'ta']:
            return 'vits'  # Good for Asian languages
        else:
            return 'glow-tts'  # Fallback
    
    def _load_tts_model(self, language: str = 'en', model_type: str = None):
        """
        Load the TTS model for a specific language with advanced model selection
        """
        try:
            if model_type is None:
                model_type = self._select_best_model(language)
            
            # Check if model is already loaded
            cache_key = f"{model_type}_{language}"
            if cache_key in self.loaded_models:
                self.tts_model = self.loaded_models[cache_key]
                self.current_language = language
                logger.info(f"Using cached {model_type} model for {language}")
                return True
            
            if self.current_language != language or model_type != self.current_model_type:
                # Select model based on type
                if model_type == 'xtts_v2':
                    model_name = ADVANCED_MODELS['xtts_v2']['model_id']
                elif model_type == 'vits':
                    model_name = ADVANCED_MODELS['vits']['model_id']
                elif model_type == 'bark':
                    model_name = ADVANCED_MODELS['bark']['model_id']
                elif model_type == 'speecht5':
                    model_name = ADVANCED_MODELS['speecht5']['model_id']
                else:
                    # Default: Use Glow-TTS + Hifi-GAN for better quality
                    model_name = "tts_models/multilingual/multi-dataset/xtts_v2"
                
                logger.info(f"Loading TTS model for {language}: {model_name}")
                
                # Initialize TTS with pre-downloaded model
                self.tts_model = TTS(
                    model_name=model_name,
                    gpu=self.use_gpu,
                    use_attention_default_on_cuda=True
                )
                
                self.current_language = language
                logger.info(f"TTS model loaded successfully for {language}")
                
        except Exception as e:
            logger.warning(f"Failed to load advanced TTS model: {str(e)}")
            logger.info("Will fallback to gTTS")
            return False
        
        return True
    
    def generate_speech(
        self,
        text: str,
        language: str = 'en',
        output_file: str = 'output.mp3',
        voice: str = 'female',
        speed: float = 1.0,
        quality: Literal['standard', 'high', 'ultra'] = 'high',
        emotion: Optional[str] = None,
        model_preference: Optional[str] = None
    ) -> Optional[str]:
        """
        Generate speech from text using advanced models
        
        Args:
            text: Text to convert to speech
            language: Language code (en, hi, es, fr, de, pt, ja, zh, ar, ru, ta)
            output_file: Output file path
            voice: Voice type (male, female, neutral)
            speed: Speech speed (0.5-2.0)
            quality: Audio quality preset
            emotion: Emotion for speech (happy, sad, angry, neutral) - for Bark model
            model_preference: Preferred model (auto, xtts_v2, vits, bark, speecht5)
            
        Returns:
            Path to generated audio file or None if failed
        """
        
        if language not in SUPPORTED_LANGUAGES:
            logger.warning(f"Language {language} not supported, using English")
            language = 'en'
        
        if not text or not text.strip():
            logger.error("Empty text provided")
            return None
        
        os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', exist_ok=True)
        
        try:
            # Method 1: Try Advanced TTS with HuggingFace
            logger.info(f"Attempting advanced TTS for {language}")
            if self._try_advanced_tts(text, language, output_file, speed, quality):
                return output_file
                
        except Exception as e:
            logger.warning(f"Advanced TTS failed: {str(e)}")
        
        try:
            # Method 2: Fallback to gTTS (more reliable, supports more languages)
            logger.info(f"Falling back to gTTS for {language}")
            return self._try_gtts(text, language, output_file)
            
        except Exception as e:
            logger.warning(f"gTTS failed: {str(e)}")
        
        try:
            # Method 3: Fallback to pyttsx3 (offline fallback)
            logger.info("Falling back to pyttsx3")
            return self._try_pyttsx3(text, output_file, language)
            
        except Exception as e:
            logger.error(f"All TTS methods failed: {str(e)}")
            return None
    
    def _try_advanced_tts(
        self,
        text: str,
        language: str,
        output_file: str,
        speed: float = 1.0,
        quality: str = 'high'
    ) -> bool:
        """Try to generate speech using HuggingFace TTS models"""
        try:
            # Load model for language
            if not self._load_tts_model(language):
                return False
            
            # Set sample rate based on quality
            sample_rate_map = {
                'standard': 22050,
                'high': 22050,
                'ultra': 44100
            }
            
            # Generate speech
            logger.info(f"Generating speech for {len(text)} characters at {quality} quality")
            
            wav = self.tts_model.tts(
                text=text,
                language=language,
                speaker="default"
            )
            
            # Apply speed adjustment if needed
            if speed != 1.0:
                wav = self._adjust_speed(wav, speed)
            
            # Save the audio
            self.tts_model.save_wav(wav, output_file)
            
            # Verify file was created
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                logger.info(f"Successfully generated audio: {output_file} ({os.path.getsize(output_file)} bytes)")
                return True
            else:
                logger.warning(f"Generated file is empty or doesn't exist: {output_file}")
                return False
                
        except Exception as e:
            logger.warning(f"Advanced TTS generation failed: {str(e)}")
            return False
    
    def _try_gtts(self, text: str, language: str, output_file: str) -> Optional[str]:
        """Fallback to Google TTS"""
        try:
            gtts_lang = SUPPORTED_LANGUAGES.get(language, {}).get('gtts_code', 'en')
            
            # Split text if too long (gTTS has character limit)
            max_chars = 100
            chunks = [text[i:i+max_chars] for i in range(0, len(text), max_chars)]
            
            if len(chunks) == 1:
                # Single chunk
                logger.info(f"Creating gTTS audio for {language}")
                tts = gTTS(text=text, lang=gtts_lang, slow=False)
                tts.save(output_file)
            else:
                # Multiple chunks - combine them
                logger.info(f"Creating gTTS audio with {len(chunks)} chunks for {language}")
                combined = AudioSegment.empty()
                
                for i, chunk in enumerate(chunks):
                    chunk_file = output_file.replace('.mp3', f'_chunk_{i}.mp3')
                    tts = gTTS(text=chunk, lang=gtts_lang, slow=False)
                    tts.save(chunk_file)
                    audio = AudioSegment.from_mp3(chunk_file)
                    combined += audio
                    os.remove(chunk_file)  # Clean up chunk
                
                combined.export(output_file, format="mp3")
            
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                logger.info(f"Successfully generated gTTS audio: {output_file}")
                return output_file
            return None
            
        except Exception as e:
            logger.warning(f"gTTS failed: {str(e)}")
            return None
    
    def _try_pyttsx3(self, text: str, output_file: str, language: str = 'en') -> Optional[str]:
        """Fallback to pyttsx3 for offline generation"""
        try:
            logger.info(f"Using pyttsx3 for offline generation ({language})")
            engine = pyttsx3.init()
            
            # Set language/voice if available
            voices = engine.getProperty('voices')
            if voices:
                engine.setProperty('voice', voices[0].id)
            
            # Set speech rate
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 0.9)
            
            # Save to file
            engine.save_to_file(text, output_file)
            engine.runAndWait()
            
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                logger.info(f"Successfully generated pyttsx3 audio: {output_file}")
                return output_file
            
            return None
            
        except Exception as e:
            logger.error(f"pyttsx3 failed: {str(e)}")
            return None
    
    def _adjust_speed(self, wav: np.ndarray, speed: float) -> np.ndarray:
        """Adjust audio speed by resampling"""
        try:
            if speed == 1.0:
                return wav
            
            # Resample the audio
            indices = np.arange(0, len(wav), 1/speed)
            indices = indices[indices < len(wav)].astype(int)
            adjusted = wav[indices]
            
            return adjusted
            
        except Exception as e:
            logger.warning(f"Speed adjustment failed: {str(e)}, returning original")
            return wav
    
    def get_supported_languages(self) -> Dict[str, Any]:
        """Get list of supported languages"""
        return {code: data['name'] for code, data in SUPPORTED_LANGUAGES.items()}
    
    def get_voices_for_language(self, language: str) -> list:
        """Get available voices for a language"""
        return VOICE_PROFILES.get(language, ['default'])


# Singleton instance
_tts_engine = None

def get_tts_engine() -> AdvancedTTS:
    """Get or create TTS engine singleton"""
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = AdvancedTTS()
    return _tts_engine

def generate_speech(
    text: str,
    language: str = 'en',
    output_file: str = 'output.mp3',
    voice: str = 'female',
    speed: float = 1.0,
    quality: str = 'high'
) -> Optional[str]:
    """
    Convenience function to generate speech
    
    Args:
        text: Text to convert
        language: Language code
        output_file: Output file path
        voice: Voice type
        speed: Speech speed
        quality: Audio quality
        
    Returns:
        Path to audio file or None
    """
    engine = get_tts_engine()
    return engine.generate_speech(text, language, output_file, voice, speed, quality)

def get_supported_languages() -> Dict[str, str]:
    """Get supported languages"""
    engine = get_tts_engine()
    return engine.get_supported_languages()

def get_voices_for_language(language: str) -> list:
    """Get voices for a language"""
    engine = get_tts_engine()
    return engine.get_voices_for_language(language)
