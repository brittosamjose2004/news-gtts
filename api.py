from fastapi import FastAPI, HTTPException, Response, File, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Literal
import os
import json
import uuid
import asyncio
import uvicorn
from utils import (search_news, analyze_article_sentiment, perform_comparative_analysis, 
                  translate_to_hindi, translate_text, detect_language, get_language_name,
                  text_to_speech, prepare_final_report, NewsArticle)

# Initialize FastAPI app
app = FastAPI(
    title="News Summarization and Advanced TTS API",
    description="API for extracting news, performing sentiment analysis, and generating multi-language TTS audio",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Define request/response models
class CompanyRequest(BaseModel):
    company_name: str

class CompanyAnalysisRequest(BaseModel):
    company_name: str
    output_language: str = 'en'  # Language for audio output
    voice: Literal['male', 'female', 'neutral'] = 'female'
    speed: float = 1.0
    quality: Literal['standard', 'high', 'ultra'] = 'high'
    emotion: Optional[str] = None  # NEW: Emotion control
    model_preference: Optional[str] = 'auto'  # NEW: Model selection

class TextToSpeechRequest(BaseModel):
    text: str
    output_filename: Optional[str] = None
    language: str = 'en'  # Language code
    voice: Literal['male', 'female', 'neutral'] = 'female'  # Voice type
    speed: float = 1.0  # Speech speed (0.5-2.0)
    quality: Literal['standard', 'high', 'ultra'] = 'high'  # Audio quality
    emotion: Optional[str] = None  # Emotion (happy, sad, angry, neutral)
    model_preference: Optional[str] = 'auto'  # Model preference (auto, xtts_v2, vits, bark)

class SentimentAnalysisRequest(BaseModel):
    articles: List[Dict[str, Any]]

class NewsResponse(BaseModel):
    articles: List[Dict[str, Any]]

class SentimentResponse(BaseModel):
    sentiment_analysis: Dict[str, Any]

class TextToSpeechResponse(BaseModel):
    audio_file: str
    text: str
    language: str
    voice: str
    quality: str

class LanguagesResponse(BaseModel):
    languages: Dict[str, str]

class VoicesResponse(BaseModel):
    voices: List[str]

# Create a directory for audio files if it doesn't exist
os.makedirs("audio_files", exist_ok=True)

# API endpoints
@app.get("/")
async def root():
    """Root endpoint to check if API is running."""
    return {"message": "News Summarization and Advanced TTS API is running", "version": "2.0.0"}

@app.get("/api/languages", response_model=LanguagesResponse)
async def get_supported_languages():
    """Get list of supported languages."""
    try:
        languages = {
            'en': 'English',
            'hi': 'Hindi',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'pt': 'Portuguese',
            'ja': 'Japanese',
            'zh': 'Chinese (Mandarin)',
            'ar': 'Arabic',
            'ru': 'Russian',
            'ta': 'Tamil'
        }
        return {"languages": languages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/voices/{language}", response_model=VoicesResponse)
async def get_voices(language: str):
    """Get available voices for a language."""
    try:
        voice_map = {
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
        
        voices = voice_map.get(language, ['male', 'female'])
        return {"voices": voices}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/get_news", response_model=NewsResponse)
async def get_news(request: CompanyRequest):
    """Fetch news articles about a specific company."""
    try:
        company_name = request.company_name
        articles = search_news(company_name)
        
        if not articles:
            raise HTTPException(status_code=404, detail=f"No news articles found for {company_name}")
        
        # Convert NewsArticle objects to dictionaries
        article_data = [article.to_dict() for article in articles]
        
        return {"articles": article_data}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze_sentiment", response_model=SentimentResponse)
async def analyze_sentiment(request: SentimentAnalysisRequest):
    """Analyze sentiment of provided articles."""
    try:
        # Convert dictionaries back to NewsArticle objects
        articles = []
        for article_dict in request.articles:
            article = NewsArticle(
                title=article_dict["title"],
                url=article_dict["url"],
                content=article_dict["content"],
                summary=article_dict.get("summary", ""),
                source=article_dict.get("source", ""),
                date=article_dict.get("date", ""),
                sentiment=article_dict.get("sentiment", ""),
                topics=article_dict.get("topics", [])
            )
            articles.append(article)
        
        # Perform detailed sentiment analysis for each article
        detailed_sentiment = [analyze_article_sentiment(article) for article in articles]
        
        # Perform comparative analysis
        comparative_analysis = perform_comparative_analysis(articles)
        
        return {
            "sentiment_analysis": {
                "detailed_sentiment": detailed_sentiment,
                "comparative_analysis": comparative_analysis
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate_speech", response_model=TextToSpeechResponse)
async def generate_speech(request: TextToSpeechRequest):
    """
    Convert text to speech with multi-language support.
    
    Parameters:
    - text: Text to convert
    - language: Language code (en, hi, es, fr, de, pt, ja, zh, ar, ru)
    - voice: Voice type (male, female, neutral)
    - speed: Speech speed (0.5-2.0)
    - quality: Audio quality (standard, high, ultra)
    """
    try:
        text = request.text
        language = request.language.lower()
        
        # Generate a unique filename if not provided
        output_filename = request.output_filename
        if not output_filename:
            unique_id = uuid.uuid4().hex
            output_filename = f"audio_files/{unique_id}.mp3"
        elif not output_filename.startswith("audio_files/"):
            output_filename = f"audio_files/{output_filename}"
        
        # For non-English languages, translate if needed
        translated_text = text
        if language != 'en':
            translated_text = translate_text(text, target_language=language, source_language='auto')
        
        # Convert text to speech
        audio_file = text_to_speech(
            translated_text,
            output_filename,
            language=language,
            voice=request.voice,
            speed=request.speed,
            quality=request.quality,
            emotion=request.emotion,
            model_preference=request.model_preference
        )
        
        if not audio_file:
            raise HTTPException(status_code=500, detail="Failed to generate audio file")
        
        return {
            "audio_file": audio_file,
            "text": translated_text,
            "language": language,
            "voice": request.voice,
            "quality": request.quality
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/complete_analysis")
async def complete_analysis(request: CompanyAnalysisRequest):
    """
    Perform complete analysis for a company with multi-language audio output.
    
    Parameters:
    - company_name: Company to analyze
    - output_language: Language for audio output (en, hi, es, fr, de, pt, ja, zh, ar, ru)
    - voice: Voice type (male, female, neutral)
    - speed: Speech speed (0.5-2.0)
    - quality: Audio quality (standard, high, ultra)
    """
    try:
        company_name = request.company_name
        output_language = request.output_language.lower()
        
        # Log the start of analysis
        print(f"Starting complete analysis for company: {company_name} with output language: {output_language}")
        
        # Step 1: Get news articles
        print("Step 1: Fetching news articles...")
        articles = search_news(company_name, num_articles=5)
        print(f"Found {len(articles)} articles for {company_name}")
        
        if not articles:
            raise HTTPException(status_code=404, detail=f"No news articles found for {company_name}")
        
        # Step 2: Perform comparative analysis
        print("Step 2: Performing comparative analysis...")
        comparative_analysis = perform_comparative_analysis(articles)
        print("Comparative analysis completed")
        
        # Step 3: Prepare final report
        print("Step 3: Preparing final report...")
        final_report = prepare_final_report(company_name, articles, comparative_analysis)
        print("Final report prepared")
        
        # Step 4: Generate multi-language TTS
        print(f"Step 4: Generating TTS in {get_language_name(output_language)}...")
        unique_id = uuid.uuid4().hex
        output_filename = f"audio_files/{unique_id}.mp3"
        
        # Get the summary for TTS in the requested language
        summary_text = final_report.get("Summary", final_report.get("Hindi Summary", ""))
        
        # Translate summary to requested language if needed
        if output_language != 'en':
            summary_text = translate_text(summary_text, target_language=output_language, source_language='en')
        
        print(f"Converting {output_language} text to speech (length: {len(summary_text)} characters)")
        
        audio_file = text_to_speech(
            summary_text,
            output_filename,
            language=output_language,
            voice=request.voice,
            speed=request.speed,
            quality=request.quality,
            emotion=request.emotion,
            model_preference=request.model_preference
        )
        
        # Format the response
        formatted_response = {
            "Company": company_name,
            "Articles": final_report["Articles"],
            "Comparative Sentiment Score": {
                "Sentiment Distribution": comparative_analysis["Sentiment Distribution"],
                "Coverage Differences": comparative_analysis["Coverage Differences"],
                "Topic Overlap": {
                    "Common Topics": comparative_analysis["Topic Overlap"]["Common Topics Across All"],
                }
            },
            "Final Sentiment Analysis": comparative_analysis["Final Sentiment Analysis"],
            "Output Language": get_language_name(output_language),
        }
        
        # Format the unique topics by article
        unique_topics = comparative_analysis["Topic Overlap"]["Unique Topics By Article"]
        for article_idx, topics in unique_topics.items():
            article_num = int(article_idx) + 1
            formatted_response["Comparative Sentiment Score"]["Topic Overlap"][f"Unique Topics in Article {article_num}"] = topics
        
        # Handle single article case
        if len(articles) <= 1:
            formatted_response["Comparative Sentiment Score"]["Coverage Differences"] = [
                {
                    "Comparison": f"Only one article about {company_name} was found, limiting comparative analysis.",
                    "Impact": "Unable to compare coverage across multiple sources for more comprehensive insights."
                }
            ]
        
        # Add audio information
        if not audio_file:
            print("Warning: Failed to generate audio file")
            formatted_response["Audio"] = "Failed to generate audio"
        else:
            print(f"Audio file generated: {audio_file}")
            formatted_response["Audio"] = f"[Play {get_language_name(output_language)} Speech]"
            formatted_response["_audio_file_path"] = audio_file
        
        # Add the summary to the response
        formatted_response["Summary"] = summary_text
        
        print("Complete analysis finished successfully")
        return formatted_response
    
    except HTTPException as he:
        print(f"HTTP Exception: {he.detail}")
        raise
    
    except Exception as e:
        # For any other exception, provide detailed error information
        import traceback
        error_trace = traceback.format_exc()
        error_message = f"Error processing request: {str(e)}"
        print(f"ERROR: {error_message}")
        print(f"Traceback: {error_trace}")
        
        # Return a more user-friendly error message
        user_message = "An error occurred during analysis. "
        
        if "timeout" in str(e).lower():
            user_message += "There was a timeout when connecting to news sources. Please try again or try another company name."
        elif "connection" in str(e).lower():
            user_message += "There was a connection issue with one of the news sources. Please check your internet connection."
        elif "not found" in str(e).lower():
            user_message += f"No information could be found for {company_name}. Please try another company name."
        else:
            user_message += "Please try again with a different company name or check the server logs for more details."
        
        raise HTTPException(status_code=500, detail=user_message)

@app.get("/api/audio/{file_name}")
async def get_audio(file_name: str):
    """Serve audio files."""
    file_path = f"audio_files/{file_name}"
    
    # Make sure the audio_files directory exists
    os.makedirs("audio_files", exist_ok=True)
    
    if not os.path.exists(file_path):
        print(f"Audio file not found: {file_path}")
        # Check if any audio files exist in the directory
        audio_files = os.listdir("audio_files") if os.path.exists("audio_files") else []
        print(f"Available audio files: {audio_files}")
        raise HTTPException(status_code=404, detail=f"Audio file {file_name} not found")
    
    try:
        # Verify the file can be opened and is not corrupt
        with open(file_path, "rb") as f:
            file_size = os.path.getsize(file_path)
            print(f"Serving audio file: {file_path} (size: {file_size} bytes)")
            if file_size == 0:
                raise HTTPException(status_code=500, detail="Audio file is empty")
    except Exception as e:
        print(f"Error accessing audio file {file_path}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error accessing audio file: {str(e)}")
    
    # Set appropriate headers for audio file
    headers = {
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0",
        "Content-Disposition": f"attachment; filename={file_name}"
    }
    
    # Determine the correct media type based on file extension
    media_type = "audio/mpeg"
    if file_name.lower().endswith(".wav"):
        media_type = "audio/wav"
    
    return FileResponse(
        path=file_path, 
        media_type=media_type, 
        headers=headers,
        filename=file_name
    )

@app.post("/api/example_format")
async def get_example_format(request: CompanyRequest):
    """
    Get analysis results in the example format specified.
    This endpoint provides results that exactly match the requested output format.
    """
    try:
        # Get the base analysis
        company_name = request.company_name
        result = await complete_analysis(request)
        
        # Format it to match the example output
        formatted_output = {
            "Company": result["Company"],
            "Articles": result["Articles"],
            "Comparative Sentiment Score": {
                "Sentiment Distribution": result["Comparative Sentiment Score"]["Sentiment Distribution"],
                "Coverage Differences": result["Comparative Sentiment Score"]["Coverage Differences"],
                "Topic Overlap": result["Comparative Sentiment Score"]["Topic Overlap"]
            },
            "Final Sentiment Analysis": result["Final Sentiment Analysis"],
            "Audio": "[Play Hindi Speech]" if result.get("Audio") else "No audio available"
        }
        
        return formatted_output
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating example format: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True) 