"""
Utility functions optimized for Modal deployment
Lightweight versions with only essential dependencies
"""

import requests
import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import json


def search_news(company_name: str, num_articles: int = 10) -> List[Dict[str, Any]]:
    """
    Search for news articles about a company using Google News
    """
    articles = []
    
    try:
        # Use Google News RSS feed
        search_query = company_name.replace(" ", "+")
        url = f"https://news.google.com/rss/search?q={search_query}&hl=en-US&gl=US&ceid=US:en"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'xml')
        items = soup.find_all('item')[:num_articles]
        
        for item in items:
            article = {
                'title': item.title.text if item.title else "",
                'link': item.link.text if item.link else "",
                'date': item.pubDate.text if item.pubDate else "",
                'summary': item.description.text if item.description else "",
                'source': 'Google News'
            }
            articles.append(article)
            
    except Exception as e:
        print(f"Error searching news: {e}")
        # Return mock data for demo purposes
        articles = [{
            'title': f'Latest news about {company_name}',
            'link': 'https://example.com',
            'date': '2024-01-01',
            'summary': f'Recent developments at {company_name} show promising growth.',
            'source': 'Demo'
        }]
    
    return articles


def analyze_sentiment_batch(articles: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze sentiment of multiple articles using VADER
    """
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    
    analyzer = SentimentIntensityAnalyzer()
    sentiments = []
    scores = []
    
    for article in articles:
        text = f"{article.get('title', '')} {article.get('summary', '')}"
        sentiment_scores = analyzer.polarity_scores(text)
        
        compound_score = sentiment_scores['compound']
        scores.append(compound_score)
        
        if compound_score >= 0.05:
            sentiment = 'Positive'
        elif compound_score <= -0.05:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'
        
        sentiments.append(sentiment)
    
    # Calculate overall sentiment
    avg_score = sum(scores) / len(scores) if scores else 0
    
    if avg_score >= 0.05:
        overall = 'Positive'
    elif avg_score <= -0.05:
        overall = 'Negative'
    else:
        overall = 'Neutral'
    
    return {
        'overall_sentiment': overall,
        'average_score': avg_score,
        'sentiments': sentiments,
        'scores': scores
    }


def translate_text(text: str, target_lang: str = 'hi', source_lang: str = 'en') -> str:
    """
    Translate text using deep-translator
    """
    try:
        from deep_translator import GoogleTranslator
        
        # Language mappings
        lang_map = {
            'en': 'en', 'hi': 'hi', 'es': 'es', 'fr': 'fr',
            'de': 'de', 'pt': 'pt', 'ja': 'ja', 'zh': 'zh-CN',
            'ar': 'ar', 'ru': 'ru', 'ta': 'ta'
        }
        
        target_code = lang_map.get(target_lang, target_lang)
        source_code = lang_map.get(source_lang, source_lang)
        
        translator = GoogleTranslator(source=source_code, target=target_code)
        
        # Translate in chunks if text is long
        if len(text) > 4000:
            chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
            translated_chunks = [translator.translate(chunk) for chunk in chunks]
            return " ".join(translated_chunks)
        else:
            return translator.translate(text)
            
    except Exception as e:
        print(f"Translation error: {e}")
        return text  # Return original if translation fails


def perform_comparative_analysis(articles: List[Dict[str, Any]], 
                                 sentiment_results: Dict[str, Any]) -> str:
    """
    Perform comparative analysis of articles
    """
    try:
        positive_count = sentiment_results['sentiments'].count('Positive')
        negative_count = sentiment_results['sentiments'].count('Negative')
        neutral_count = sentiment_results['sentiments'].count('Neutral')
        
        total = len(articles)
        
        analysis = f"""
Comparative Analysis Summary:

Total Articles Analyzed: {total}
- Positive: {positive_count} ({positive_count/total*100:.1f}%)
- Negative: {negative_count} ({negative_count/total*100:.1f}%)
- Neutral: {neutral_count} ({neutral_count/total*100:.1f}%)

Overall Sentiment: {sentiment_results['overall_sentiment']}
Average Sentiment Score: {sentiment_results['average_score']:.3f}

Key Findings:
"""
        
        if positive_count > negative_count:
            analysis += "- Predominantly positive coverage suggesting favorable market perception.\n"
        elif negative_count > positive_count:
            analysis += "- Predominantly negative coverage indicating potential challenges or concerns.\n"
        else:
            analysis += "- Balanced coverage with mixed sentiment across sources.\n"
        
        # Add article titles
        analysis += "\nRecent Headlines:\n"
        for i, article in enumerate(articles[:3], 1):
            analysis += f"{i}. {article.get('title', 'N/A')}\n"
        
        return analysis
        
    except Exception as e:
        print(f"Analysis error: {e}")
        return "Analysis could not be completed."


def text_to_speech_modal(text: str, 
                        output_file: str,
                        language: str = 'en',
                        voice: str = 'neutral',
                        speed: float = 1.0,
                        quality: str = 'high',
                        emotion: Optional[str] = None,
                        model_preference: str = 'auto') -> str:
    """
    Generate speech using TTS models - Modal optimized version
    """
    import os
    
    try:
        # Try advanced TTS first if GPU available
        if model_preference in ['bark', 'xtts_v2', 'vits'] and os.path.exists('/dev/nvidia0'):
            try:
                from TTS.api import TTS
                import torch
                
                # Select model based on preference and language
                if model_preference == 'bark' or (model_preference == 'auto' and emotion):
                    model_name = 'tts_models/multilingual/multi-dataset/bark'
                elif model_preference == 'xtts_v2' or model_preference == 'auto':
                    model_name = 'tts_models/multilingual/multi-dataset/xtts_v2'
                elif model_preference == 'vits':
                    model_name = 'tts_models/multilingual/multi-dataset/vits'
                else:
                    model_name = 'tts_models/en/ljspeech/tacotron2-DDC'
                
                device = "cuda" if torch.cuda.is_available() else "cpu"
                tts = TTS(model_name=model_name, progress_bar=False).to(device)
                
                # Generate speech
                tts.tts_to_file(
                    text=text[:1000],  # Limit text length
                    file_path=output_file,
                    language=language if 'multilingual' in model_name else None,
                    speaker=voice if hasattr(tts, 'speakers') else None
                )
                
                print(f"Generated audio with {model_name}")
                return output_file
                
            except Exception as e:
                print(f"Advanced TTS failed: {e}, falling back to gTTS")
        
        # Fallback to gTTS (fast and reliable)
        from gtts import gTTS
        
        lang_map = {
            'en': 'en', 'hi': 'hi', 'es': 'es', 'fr': 'fr',
            'de': 'de', 'pt': 'pt', 'ja': 'ja', 'zh': 'zh-CN',
            'ar': 'ar', 'ru': 'ru', 'ta': 'ta'
        }
        
        gtts_lang = lang_map.get(language, 'en')
        
        # Adjust speed
        slow = speed < 0.9
        
        tts = gTTS(text=text, lang=gtts_lang, slow=slow)
        
        # Save as mp3 first
        mp3_file = output_file.replace('.wav', '.mp3')
        tts.save(mp3_file)
        
        # Convert to wav if needed
        if output_file.endswith('.wav'):
            from pydub import AudioSegment
            audio = AudioSegment.from_mp3(mp3_file)
            
            # Adjust speed if needed
            if speed != 1.0 and speed > 0.9:
                audio = audio.speedup(playback_speed=speed)
            
            audio.export(output_file, format='wav')
            
            # Clean up mp3
            if os.path.exists(mp3_file):
                os.remove(mp3_file)
        else:
            output_file = mp3_file
        
        print(f"Generated audio with gTTS ({gtts_lang})")
        return output_file
        
    except Exception as e:
        print(f"TTS error: {e}")
        # Create a silent audio file as fallback
        import numpy as np
        import soundfile as sf
        
        duration = 1  # 1 second
        sample_rate = 22050
        silence = np.zeros(int(duration * sample_rate))
        sf.write(output_file, silence, sample_rate)
        
        return output_file
