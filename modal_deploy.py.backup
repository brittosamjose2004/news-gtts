"""
Modal.com Deployment for News Summarization & Advanced TTS API
This file deploys the entire backend to Modal's serverless infrastructure
"""

import modal
import os
from typing import Optional, Dict, Any, List

# Create Modal app
app = modal.App("news-gtts-api")

# Define the container image with all dependencies
image = (
    modal.Image.debian_slim(python_version="3.10")
    .apt_install([
        "git",
        "ffmpeg",
        "libsndfile1",
        "espeak-ng",
        "libespeak-ng1"
    ])
    .pip_install([
        "fastapi==0.103.1",
        "uvicorn[standard]==0.23.2",
        "pydantic==2.3.0",
        "requests==2.31.0",
        "beautifulsoup4==4.12.2",
        "pandas==2.1.0",
        "numpy==1.24.3",
        "nltk==3.8.1",
        "vaderSentiment==3.3.2",
        "transformers==4.33.1",
        "torch==2.0.1",
        "deep-translator==1.11.4",
        "gtts==2.3.2",
        "pyttsx3==2.90",
        "pydub==0.25.1",
        "soundfile==0.12.1",
        "langdetect==1.0.9",
        "scikit-learn==1.3.0",
        "networkx==3.1",
        "TTS==0.22.0",
        "bark==1.0.0",
        "accelerate>=0.20.0",
        "xformers>=0.0.20",
        "einops>=0.6.1"
    ])
    .run_commands([
        "python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords')\"",
    ])
)

# Define volumes for model cache and audio files
model_cache = modal.Volume.from_name("tts-model-cache", create_if_missing=True)
audio_volume = modal.Volume.from_name("audio-files", create_if_missing=True)

# Import utility functions (embedded in Modal function)
@app.function(
    image=image,
    gpu="T4",  # Use T4 GPU for faster inference
    timeout=600,  # 10 minute timeout
    volumes={
        "/cache": model_cache,
        "/audio": audio_volume
    }
)
@modal.asgi_app()
def complete_analysis():
    """
    Complete news analysis endpoint - searches news, analyzes sentiment, 
    translates, and generates TTS audio
    """
    import sys
    import json
    from datetime import datetime
    
    # Set cache directories
    os.environ['HF_HOME'] = '/cache'
    os.environ['TRANSFORMERS_CACHE'] = '/cache'
    
    try:
        # Extract parameters
        company_name = data.get("company_name", "")
        output_language = data.get("output_language", "en")
        voice = data.get("voice", "neutral")
        speed = data.get("speed", 1.0)
        quality = data.get("quality", "high")
        emotion = data.get("emotion", None)
        model_preference = data.get("model_preference", "auto")
        
        if not company_name:
            return {
                "success": False,
                "error": "Missing required parameter: company_name"
            }
        
        # Import utilities
        from utils_modal import (
            search_news,
            analyze_sentiment_batch,
            translate_text,
            perform_comparative_analysis,
            text_to_speech_modal
        )
        
        # Step 1: Search for news
        print(f"Searching news for: {company_name}")
        articles = search_news(company_name, num_articles=10)
        
        if not articles:
            return {
                "success": False,
                "error": f"No news articles found for {company_name}"
            }
        
        # Step 2: Analyze sentiment
        print("Analyzing sentiment...")
        sentiment_results = analyze_sentiment_batch(articles)
        
        # Step 3: Perform comparative analysis
        print("Performing comparative analysis...")
        comparative_analysis = perform_comparative_analysis(articles, sentiment_results)
        
        # Step 4: Prepare summary text
        summary_parts = [
            f"News Analysis for {company_name}",
            "",
            f"Overall Sentiment: {sentiment_results.get('overall_sentiment', 'Neutral')}",
            f"Sentiment Score: {sentiment_results.get('average_score', 0):.2f}",
            "",
            "Summary:",
            comparative_analysis[:500]  # Limit length
        ]
        
        summary_text = "\n".join(summary_parts)
        
        # Step 5: Translate if needed
        if output_language != 'en':
            print(f"Translating to {output_language}...")
            summary_text = translate_text(summary_text, target_lang=output_language)
        
        # Step 6: Generate TTS audio
        print("Generating audio...")
        audio_filename = f"/audio/{company_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
        
        audio_file = text_to_speech_modal(
            text=summary_text,
            output_file=audio_filename,
            language=output_language,
            voice=voice,
            speed=speed,
            quality=quality,
            emotion=emotion,
            model_preference=model_preference
        )
        
        # Step 7: Read audio file and encode as base64
        import base64
        with open(audio_file, 'rb') as f:
            audio_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Prepare response
        return {
            "success": True,
            "company_name": company_name,
            "summary": summary_text,
            "sentiment": sentiment_results.get('overall_sentiment', 'Neutral'),
            "sentiment_score": sentiment_results.get('average_score', 0),
            "comparative_analysis": comparative_analysis,
            "news_articles": [
                {
                    "title": art.get('title', ''),
                    "link": art.get('link', ''),
                    "date": art.get('date', ''),
                    "summary": art.get('summary', '')[:200]  # Truncate
                }
                for art in articles[:5]  # Return top 5
            ],
            "audio_base64": audio_data,
            "language": output_language,
            "voice": voice,
            "speed": speed,
            "quality": quality,
            "emotion": emotion,
            "model_used": model_preference,
            "message": "Analysis completed successfully"
        }
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error in complete_analysis: {error_trace}")
        return {
            "success": False,
            "error": str(e),
            "details": error_trace
        }


@app.function(
    image=image,
    gpu="T4",
    timeout=300,
    volumes={
        "/cache": model_cache,
        "/audio": audio_volume
    }
)
@modal.asgi_app()
def generate_speech():
    """
    Generate speech from text
    """
    import base64
    from datetime import datetime
    
    os.environ['HF_HOME'] = '/cache'
    os.environ['TRANSFORMERS_CACHE'] = '/cache'
    
    try:
        text = data.get("text", "")
        language = data.get("language", "en")
        voice = data.get("voice", "neutral")
        speed = data.get("speed", 1.0)
        quality = data.get("quality", "high")
        emotion = data.get("emotion", None)
        model_preference = data.get("model_preference", "auto")
        
        if not text:
            return {
                "success": False,
                "error": "Missing required parameter: text"
            }
        
        from utils_modal import text_to_speech_modal
        
        audio_filename = f"/audio/speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
        
        audio_file = text_to_speech_modal(
            text=text,
            output_file=audio_filename,
            language=language,
            voice=voice,
            speed=speed,
            quality=quality,
            emotion=emotion,
            model_preference=model_preference
        )
        
        # Read and encode audio
        with open(audio_file, 'rb') as f:
            audio_data = base64.b64encode(f.read()).decode('utf-8')
        
        return {
            "success": True,
            "audio_base64": audio_data,
            "text_length": len(text),
            "language": language,
            "model_used": model_preference
        }
        
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "details": traceback.format_exc()
        }


@app.function(image=image)
@modal.asgi_app()
def health():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "version": "3.0",
        "supported_languages": ["en", "hi", "es", "fr", "de", "pt", "ja", "zh", "ar", "ru", "ta"],
        "supported_models": ["bark", "xtts_v2", "vits", "speecht5"],
        "features": ["emotion_control", "voice_cloning", "multi_language"]
    }


@app.function(image=image)
@modal.asgi_app()
def get_languages():
    """
    Get supported languages
    """
    return {
        "languages": {
            "en": "English",
            "hi": "Hindi",
            "es": "Spanish",
            "fr": "French",
            "de": "German",
            "pt": "Portuguese",
            "ja": "Japanese",
            "zh": "Chinese (Mandarin)",
            "ar": "Arabic",
            "ru": "Russian",
            "ta": "Tamil"
        }
    }


# Local testing entry point
@app.local_entrypoint()
def main():
    """
    Test the deployment locally
    """
    test_data = {
        "company_name": "Tesla",
        "output_language": "en",
        "voice": "neutral",
        "speed": 1.0,
        "quality": "high"
    }
    
    print("Testing complete_analysis endpoint...")
    result = complete_analysis.remote(test_data)
    print(f"Result: {result.get('success', False)}")
    if result.get('success'):
        print(f"Company: {result.get('company_name')}")
        print(f"Sentiment: {result.get('sentiment')}")
        print(f"Articles found: {len(result.get('news_articles', []))}")
    else:
        print(f"Error: {result.get('error')}")
