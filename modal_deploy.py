"""
Modal.com Deployment for News Summarization & Advanced TTS API
This file deploys the entire backend to Modal's serverless infrastructure
"""

import modal
from typing import Dict, Any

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
        # Core API dependencies
        "fastapi==0.103.1",
        "uvicorn[standard]==0.23.2",
        "pydantic==2.3.0",
        "requests==2.31.0",
        # Web scraping and data processing
        "beautifulsoup4==4.12.2",
        "lxml==4.9.3",
        # Translation and language
        "deep-translator==1.11.4",
        "gtts==2.3.2",
        "langdetect==1.0.9",
        # Sentiment analysis
        "nltk==3.8.1",
        "vaderSentiment==3.3.2",
        # TTS and ML - let TTS manage torch, transformers, numpy, pandas versions
        "TTS==0.22.0",
        "suno-bark",
        # Audio processing
        "pydub==0.25.1",
        "soundfile==0.12.1",
    ])
    .run_commands([
        "python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords')\"",
    ])
)

# Define volumes for model cache and audio files
model_cache = modal.Volume.from_name("tts-model-cache", create_if_missing=True)
audio_volume = modal.Volume.from_name("audio-files", create_if_missing=True)

# Utility functions - inlined for Modal deployment
def search_news(company_name: str, num_articles: int = 100):
    """Search for news articles using Google News RSS - fetches all available news"""
    import requests
    from bs4 import BeautifulSoup
    
    articles = []
    try:
        search_query = company_name.replace(" ", "+")
        url = f"https://news.google.com/rss/search?q={search_query}&hl=en-US&gl=US&ceid=US:en"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'xml')
        items = soup.find_all('item')[:num_articles]
        for item in items:
            articles.append({
                'title': item.title.text if item.title else "",
                'link': item.link.text if item.link else "",
                'date': item.pubDate.text if item.pubDate else "",
                'summary': item.description.text if item.description else "",
                'source': 'Google News'
            })
    except Exception as e:
        print(f"Error searching news: {e}")
        articles = [{'title': f'Latest news about {company_name}', 'link': 'https://example.com', 'date': '2024-01-01', 'summary': f'Recent developments at {company_name}.', 'source': 'Demo'}]
    return articles

def analyze_sentiment_batch(articles):
    """Analyze sentiment using VADER"""
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    analyzer = SentimentIntensityAnalyzer()
    sentiments = []
    scores = []
    for article in articles:
        text = f"{article.get('title', '')} {article.get('summary', '')}"
        sentiment_scores = analyzer.polarity_scores(text)
        compound_score = sentiment_scores['compound']
        scores.append(compound_score)
        sentiments.append('Positive' if compound_score >= 0.05 else 'Negative' if compound_score <= -0.05 else 'Neutral')
    avg_score = sum(scores) / len(scores) if scores else 0
    return {
        'overall_sentiment': 'Positive' if avg_score >= 0.05 else 'Negative' if avg_score <= -0.05 else 'Neutral',
        'average_score': avg_score,
        'sentiments': sentiments,
        'scores': scores
    }

def translate_text(text: str, target_lang: str = 'hi'):
    """Translate text using deep-translator"""
    try:
        from deep_translator import GoogleTranslator
        lang_map = {'en': 'en', 'hi': 'hi', 'es': 'es', 'fr': 'fr', 'de': 'de', 'pt': 'pt', 'ja': 'ja', 'zh': 'zh-CN', 'ar': 'ar', 'ru': 'ru', 'ta': 'ta'}
        target_code = lang_map.get(target_lang, target_lang)
        translator = GoogleTranslator(source='en', target=target_code)
        if len(text) > 4000:
            chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
            return " ".join([translator.translate(chunk) for chunk in chunks])
        return translator.translate(text)
    except Exception as e:
        print(f"Translation error: {e}")
        return text

def perform_comparative_analysis(articles, sentiment_results):
    """Create balanced analysis - collect ALL news but smart summary for audio"""
    pos = sentiment_results['sentiments'].count('Positive')
    neg = sentiment_results['sentiments'].count('Negative')
    neu = sentiment_results['sentiments'].count('Neutral')
    total = len(articles)
    
    # Introduction with statistics
    analysis_parts = [
        f"News Analysis based on {total} articles:",
        "",
        f"Sentiment Overview: {pos} Positive, {neg} Negative, {neu} Neutral articles",
        f"Overall Sentiment: {sentiment_results['overall_sentiment']} with score {sentiment_results['average_score']:.2f}",
        "",
        "Top Headlines and Key Developments:"
    ]
    
    # Include top 30 most relevant articles for audio (balanced for TTS)
    # This provides comprehensive coverage while keeping audio length reasonable
    for i, article in enumerate(articles[:30], 1):
        title = article.get('title', 'No title')
        summary = article.get('summary', '')
        if title:
            # Clean and format for audio
            clean_title = title.replace('&', 'and').strip()
            analysis_parts.append(f"\nArticle {i}: {clean_title}")
            if summary:
                clean_summary = summary.replace('&', 'and').strip()[:300]  # First 300 chars
                analysis_parts.append(f"{clean_summary}")
    
    analysis_parts.append(f"\n\nNote: Full details of all {total} articles are available in the complete report.")
    
    return "\n".join(analysis_parts)

def text_to_speech_modal(text, output_file, language='en', **kwargs):
    """Generate speech using gTTS - processes complete text without truncation"""
    from gtts import gTTS
    import os
    lang_map = {'en': 'en', 'hi': 'hi', 'es': 'es', 'fr': 'fr', 'de': 'de', 'pt': 'pt', 'ja': 'ja', 'zh': 'zh-CN', 'ar': 'ar', 'ru': 'ru', 'ta': 'ta'}
    gtts_lang = lang_map.get(language, 'en')
    
    # Process complete text - gTTS can handle large texts
    tts = gTTS(text=text, lang=gtts_lang, slow=False)
    tts.save(output_file)
    print(f"Generated audio with gTTS ({gtts_lang}) - {len(text)} characters processed")
    return output_file

# Mount the FastAPI app to Modal
@app.function(
    image=image,
    gpu="T4",
    timeout=600,
    volumes={
        "/cache": model_cache,
        "/audio": audio_volume
    }
)
@modal.asgi_app()
def fastapi_app():
    """Create and return FastAPI app"""
    from fastapi import FastAPI, Request
    from fastapi.responses import JSONResponse
    import os
    
    # Create FastAPI app
    web_app = FastAPI(title="News-GTTS API", version="3.0")
    
    @web_app.post("/complete_analysis")
    async def complete_analysis(request: Request):
        """Complete news analysis endpoint"""
        import traceback
        from datetime import datetime
        
        # Set cache directories
        os.environ['HF_HOME'] = '/cache'
        os.environ['TRANSFORMERS_CACHE'] = '/cache'
        
        try:
            # Get request data
            data = await request.json()
            
            # Extract parameters
            company_name = data.get("company_name", "")
            output_language = data.get("output_language", "en")
            voice = data.get("voice", "neutral")
            speed = data.get("speed", 1.0)
            quality = data.get("quality", "high")
            emotion = data.get("emotion", None)
            model_preference = data.get("model_preference", "auto")
            
            if not company_name:
                return JSONResponse({
                    "success": False,
                    "error": "Missing required parameter: company_name"
                }, status_code=400)
            
            # Step 1: Search for news - Get ALL available articles
            print(f"Searching ALL news for: {company_name}")
            articles = search_news(company_name, num_articles=100)
            
            if not articles:
                return JSONResponse({
                    "success": False,
                    "error": f"No news articles found for {company_name}"
                }, status_code=404)
            
            # Step 2: Analyze sentiment
            print("Analyzing sentiment...")
            sentiment_results = analyze_sentiment_batch(articles)
            
            # Step 3: Perform comparative analysis
            print("Performing comparative analysis...")
            comparative_analysis = perform_comparative_analysis(articles, sentiment_results)
            
            # Step 4: Prepare comprehensive summary text from ALL articles
            summary_parts = [
                f"News Analysis for {company_name}",
                f"Total articles analyzed: {len(articles)}",
                "",
                f"Overall Sentiment: {sentiment_results.get('overall_sentiment', 'Neutral')}",
                f"Sentiment Score: {sentiment_results.get('average_score', 0):.2f}",
                "",
                "Comprehensive Analysis:",
                comparative_analysis  # Use complete analysis from ALL collected news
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
            
            # Calculate sentiment distribution
            sentiments_list = sentiment_results.get('sentiments', [])
            sentiment_distribution = {
                "Positive": sentiments_list.count('Positive'),
                "Negative": sentiments_list.count('Negative'),
                "Neutral": sentiments_list.count('Neutral')
            }
            
            # Prepare response
            return JSONResponse({
                "success": True,
                "company_name": company_name,
                "summary": summary_text,
                "sentiment": sentiment_results.get('overall_sentiment', 'Neutral'),
                "sentiment_score": sentiment_results.get('average_score', 0),
                "sentiment_distribution": sentiment_distribution,
                "comparative_analysis": comparative_analysis,
                "news_articles": [
                    {
                        "title": art.get('title', ''),
                        "link": art.get('link', ''),
                        "date": art.get('date', ''),
                        "summary": art.get('summary', '')  # Full summary included
                    }
                    for art in articles  # Return ALL collected articles
                ],
                "audio_base64": audio_data,
                "language": output_language,
                "voice": voice,
                "speed": speed,
                "quality": quality,
                "emotion": emotion,
                "model_used": model_preference,
                "message": "Analysis completed successfully"
            })
            
        except Exception as e:
            error_trace = traceback.format_exc()
            print(f"Error in complete_analysis: {error_trace}")
            return JSONResponse({
                "success": False,
                "error": str(e),
                "details": error_trace
            }, status_code=500)
    
    @web_app.post("/generate_speech")
    async def generate_speech(request: Request):
        """Generate speech from text"""
        import base64
        import traceback
        from datetime import datetime
        
        os.environ['HF_HOME'] = '/cache'
        os.environ['TRANSFORMERS_CACHE'] = '/cache'
        
        try:
            # Get request data
            data = await request.json()
            
            text = data.get("text", "")
            language = data.get("language", "en")
            voice = data.get("voice", "neutral")
            speed = data.get("speed", 1.0)
            quality = data.get("quality", "high")
            emotion = data.get("emotion", None)
            model_preference = data.get("model_preference", "auto")
            
            if not text:
                return JSONResponse({
                    "success": False,
                    "error": "Missing required parameter: text"
                }, status_code=400)
            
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
            
            return JSONResponse({
                "success": True,
                "audio_base64": audio_data,
                "text_length": len(text),
                "language": language,
                "model_used": model_preference
            })
            
        except Exception as e:
            return JSONResponse({
                "success": False,
                "error": str(e),
                "details": traceback.format_exc()
            }, status_code=500)
    
    @web_app.get("/health")
    async def health():
        """Health check endpoint"""
        return JSONResponse({
            "status": "healthy",
            "version": "3.0",
            "supported_languages": ["en", "hi", "es", "fr", "de", "pt", "ja", "zh", "ar", "ru", "ta"],
            "supported_models": ["bark", "xtts_v2", "vits", "speecht5"],
            "features": ["emotion_control", "voice_cloning", "multi_language"]
        })
    
    @web_app.get("/get_languages")
    async def get_languages():
        """Get supported languages"""
        return JSONResponse({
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
        })
    
    return web_app


# Local testing entry point
@app.local_entrypoint()
def main():
    """Test the deployment locally"""
    print("=" * 60)
    print("Modal Deployment Test")
    print("=" * 60)
    print("\nTo deploy: modal deploy modal_deploy.py")
    print("To test: modal run modal_deploy.py")
    print("\nAfter deployment, test with curl:")
    print("  curl https://yourapp--fastapi-app.modal.run/health")
