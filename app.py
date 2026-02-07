import streamlit as st
import requests
import pandas as pd
import json
import os
import matplotlib.pyplot as plt
import seaborn as sns
import base64
from io import BytesIO
from PIL import Image, ImageEnhance
import time
import threading
import subprocess
from typing import Dict, Any, List
from pathlib import Path

# Configure page settings for Hugging Face Spaces
st.set_page_config(
    page_title="News Summarization & TTS",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load configuration
@st.cache_data
def load_config():
    """Load API configuration from config.json"""
    config_path = Path("config.json")
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    else:
        # Default configuration
        return {
            "api_mode": "local",
            "deployment": {
                "local": {
                    "enabled": True,
                    "base_url": "http://localhost:8000"
                },
                "modal": {
                    "enabled": False,
                    "base_url": "https://yourapp.modal.run"
                }
            }
        }

# Get API configuration
config = load_config()
API_MODE = config.get("api_mode", "local")
API_CONFIG = config["deployment"][API_MODE]
API_ENABLED = API_CONFIG.get("enabled", True)
API_TIMEOUT = config.get("app_settings", {}).get("api_timeout", 60)
COLD_START_TIMEOUT = API_CONFIG.get("cold_start_timeout", 60)

# Start the API in the background
def start_api():
    process = subprocess.Popen(["python", "api.py"])
    print(f"Started API server with PID {process.pid}")
    return process

# Check if the API is already running, if not start it
@st.cache_resource
def ensure_api_running():
    """Ensure API is accessible (local or Modal)"""
    
    # If using Modal, just check if endpoint is accessible
    if API_MODE == "modal":
        try:
            # Get Modal endpoint URL
            if "endpoints" in API_CONFIG and "health" in API_CONFIG["endpoints"]:
                health_url = f"{API_CONFIG['base_url']}{API_CONFIG['endpoints']['health']}"
            else:
                health_url = f"{API_CONFIG['base_url']}/health"
            
            response = requests.get(health_url, timeout=COLD_START_TIMEOUT)
            if response.status_code == 200:
                st.sidebar.success("✅ Modal API is accessible")
                return True
            else:
                st.sidebar.warning("⚠️ Modal API returned non-200 status")
                return True  # Still allow to proceed
        except Exception as e:
            st.sidebar.error(f"❌ Cannot reach Modal API: {str(e)}")
            return False
    
    # Local mode - start API if needed
    try:
        # Try to connect to the API
        response = requests.get("http://localhost:8000/docs", timeout=2)
        if response.status_code == 200:
            st.sidebar.success("✅ Local API server is running")
            print("API already running")
            return True
    except Exception as e:
        print(f"API not running: {str(e)}")
        pass
    
    # API not running, start it
    print("Starting API server...")
    st.sidebar.info("Starting API server...")
    
    # Start API in a separate thread
    api_process = start_api()
    
    # Wait for API to start
    api_started = False
    retries = 0
    max_retries = 15
    
    while not api_started and retries < max_retries:
        try:
            time.sleep(2)
            response = requests.get("http://localhost:8000/docs", timeout=2)
            if response.status_code == 200:
                api_started = True
                st.sidebar.success("✅ Local API server is running")
                print("API server started successfully")
                return True
        except:
            retries += 1
            print(f"Waiting for API to start... (attempt {retries}/{max_retries})")
    
    if not api_started:
        st.sidebar.error("❌ Failed to start local API server")
        print("Failed to start API server")
        return False

# Get API Base URL and endpoints
if API_MODE == "modal" and "endpoints" in API_CONFIG:
    # Modal mode with specific endpoints
    API_ENDPOINTS = API_CONFIG["endpoints"]
    API_BASE_URL = API_CONFIG.get("base_url", "")
else:
    # Local mode or Modal without specific endpoints
    API_BASE_URL = API_CONFIG.get("base_url", "http://localhost:8000")
    API_ENDPOINTS = None

# Function to create plot for sentiment distribution
def plot_sentiment_distribution(sentiment_data):
    # Extract and combine sentiment categories
    categories = []
    counts = []
    
    # Process all sentiment categories
    for category, count in sentiment_data.items():
        if count > 0:  # Only include non-zero categories
            categories.append(category)
            counts.append(count)
    
    # Create a DataFrame for easier plotting
    df = pd.DataFrame({
        'Sentiment': categories,
        'Count': counts
    })
    
    # Set up colors based on sentiment
    colors = []
    for sentiment in df['Sentiment']:
        if sentiment == 'Positive' or sentiment == 'Slightly Positive':
            colors.append('#10B981')  # Green
        elif sentiment == 'Negative' or sentiment == 'Slightly Negative':
            colors.append('#EF4444')  # Red
        else:
            colors.append('#6B7280')  # Gray
    
    # Create matplotlib figure
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(df['Sentiment'], df['Count'], color=colors)
    
    # Add count labels on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                str(int(height)), ha='center', va='bottom')
    
    # Add labels and title
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Number of Articles')
    ax.set_title('Sentiment Distribution')
    
    # Improve aesthetics
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    return fig

# Function to create word cloud
def display_word_cloud(topics):
    from wordcloud import WordCloud
    
    # Convert topics to text with frequency
    text = " ".join(topics)
    
    # Generate word cloud
    wordcloud = WordCloud(
        width=400,
        height=200,
        background_color='white',
        colormap='viridis',
        max_words=100,
        contour_width=1
    ).generate(text)
    
    # Display word cloud
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    
    return fig

# Function to generate the example output format
def generate_example_output(company_name: str) -> str:
    """
    Generate output in the example format for the given company.
    Returns the formatted JSON as a string.
    """
    try:
        # Make API request to get the analysis data
        url = f"{API_BASE_URL}/api/complete_analysis"
        response = requests.post(url, json={"company_name": company_name})
        response.raise_for_status()
        data = response.json()
        
        # Format the data to match the example output format exactly
        formatted_output = {
            "Company": data["Company"],
            "Articles": data["Articles"],
            "Comparative Sentiment Score": {
                "Sentiment Distribution": data["Comparative Sentiment Score"]["Sentiment Distribution"],
                "Coverage Differences": data["Comparative Sentiment Score"]["Coverage Differences"],
                "Topic Overlap": data["Comparative Sentiment Score"]["Topic Overlap"]
            },
            "Final Sentiment Analysis": data["Final Sentiment Analysis"],
            "Audio": "[Play Hindi Speech]" if data.get("Audio") else "No audio available"
        }
        
        # Convert to JSON string with proper formatting
        return json.dumps(formatted_output, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": str(e),
            "message": "Failed to generate example output"
        }, indent=2)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 600;
        color: #1E3A8A;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 500;
        color: #3B82F6;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
    }
    .info-text {
        color: #6B7280;
        font-style: italic;
    }
    .section-divider {
        margin-top: 2rem;
        margin-bottom: 2rem;
        border-bottom: 1px solid #E5E7EB;
    }
    .stButton>button {
        background-color: #2563EB;
        color: white;
        border-radius: 0.375rem;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    .stButton>button:hover {
        background-color: #1D4ED8;
    }
    .article-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #E5E7EB;
        margin-bottom: 1rem;
    }
    .sentiment-positive {
        color: #10B981;
        font-weight: 500;
    }
    .sentiment-negative {
        color: #EF4444;
        font-weight: 500;
    }
    .sentiment-neutral {
        color: #6B7280;
        font-weight: 500;
    }
    .topic-tag {
        background-color: #E5E7EB;
        color: #374151;
        border-radius: 9999px;
        padding: 0.25rem 0.75rem;
        margin-right: 0.5rem;
        margin-bottom: 0.5rem;
        display: inline-block;
        font-size: 0.875rem;
    }
    .audio-container {
        margin-top: 1rem;
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #F3F4F6;
    }
    .stAlert {
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# App header
st.markdown("<h1 class='main-header'>📰 News Summarization & Advanced Text-to-Speech</h1>", unsafe_allow_html=True)
st.markdown("This application extracts news articles about a company, performs sentiment analysis, conducts comparative analysis, and generates text-to-speech output in multiple languages with advanced voice options. Choose your preferred language and voice settings, then enter a company name to get started.", unsafe_allow_html=True)

# Show API mode indicator
if API_MODE == "modal":
    st.info(f"🌐 **API Mode**: Modal Serverless | Endpoint: `{API_BASE_URL}`")
else:
    st.info(f"💻 **API Mode**: Local Server | Endpoint: `{API_BASE_URL}`")

# Start the API server when the app loads
api_running = ensure_api_running()

# Sidebar
st.sidebar.markdown("## Input Settings")
company_name = st.sidebar.text_input("Company Name", value="Tesla")

# Audio playback settings
st.sidebar.markdown("## Audio Settings")

# Language selection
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

output_language = st.sidebar.selectbox(
    "Output Language for Audio",
    options=list(languages.keys()),
    format_func=lambda x: languages[x],
    index=1  # Default to Hindi
)

# Voice selection
voices = ['male', 'female', 'neutral']
selected_voice = st.sidebar.selectbox(
    "Voice Type",
    options=voices,
    index=1  # Default to female
)

# Speech speed
audio_speed = st.sidebar.slider(
    "Speech Speed (0.5x = Slow, 1.0x = Normal, 2.0x = Fast)",
    min_value=0.5,
    max_value=2.0,
    value=1.0,
    step=0.1
)

# Audio quality
audio_quality = st.sidebar.selectbox(
    "Audio Quality",
    options=['standard', 'high', 'ultra'],
    index=1  # Default to high
)

# Emotion control (NEW)
st.sidebar.markdown("### Advanced Features")
emotion_options = ['None', 'happy', 'sad', 'angry', 'neutral']
selected_emotion = st.sidebar.selectbox(
    "Emotion (for advanced models)",
    options=emotion_options,
    index=0  # Default to None
)

# Model preference (NEW)
model_options = {
    'auto': 'Auto (Best for language)',
    'xtts_v2': 'XTTS v2 (Voice Cloning)',
    'vits': 'VITS (Fast & Quality)',
    'bark': 'Bark (Emotional)',
    'speecht5': 'SpeechT5 (Microsoft)'
}
selected_model = st.sidebar.selectbox(
    "TTS Model",
    options=list(model_options.keys()),
    format_func=lambda x: model_options[x],
    index=0  # Default to auto
)

st.sidebar.markdown("---")

# Add option to see JSON in example format
st.sidebar.markdown("## Developer Options")
show_json = st.sidebar.checkbox("Show JSON output in example format")
st.sidebar.markdown("---")

# About section
st.sidebar.markdown("## About")
st.sidebar.info("This application was upgraded with advanced features including:\n\n✨ **Multi-Language Support**: 11 languages (English, Hindi, Spanish, French, German, Portuguese, Japanese, Chinese, Arabic, Russian, Tamil)\n\n🎙️ **Advanced TTS Models**: \n- **Bark**: Emotional, expressive speech\n- **XTTS v2**: Voice cloning, 16 languages\n- **VITS**: Fast, high-quality synthesis\n- **SpeechT5**: Microsoft's multilingual TTS\n\n🎭 **Emotion Control**: Add expressiveness (happy, sad, angry, neutral)\n\n🔊 **Voice Options**: Male, Female, and Neutral voices\n\n⚙️ **Customization**: Control speech speed, audio quality, and model selection")

# Analyze button
analyze_button = st.sidebar.button("Analyze Company News", disabled=not api_running)

# Main content
if analyze_button and company_name and api_running:
    with st.spinner(f"Analyzing news for {company_name} (Output language: {languages[output_language]}). This may take a moment..."):
        try:
            # Prepare request payload with new language options
            request_payload = {
                "company_name": company_name,
                "output_language": output_language,
                "voice": selected_voice,
                "speed": audio_speed,
                "quality": audio_quality,
                "emotion": None if selected_emotion == 'None' else selected_emotion,
                "model_preference": selected_model
            }
            
            # Get the correct endpoint URL
            if API_MODE == "modal" and API_ENDPOINTS and "complete_analysis" in API_ENDPOINTS:
                api_url = f"{API_BASE_URL}{API_ENDPOINTS['complete_analysis']}"
            else:
                api_url = f"{API_BASE_URL}/api/complete_analysis"
            
            # Call the API to get results (with longer timeout)
            response = requests.post(api_url, 
                                    json=request_payload, 
                                    timeout=180)  # 3 minutes timeout
            response.raise_for_status()  # Raise exception for HTTP errors
            
            # Parse JSON response
            response_data = response.json()
            
            # Check if Modal format (with success field and different structure)
            if API_MODE == "modal" and "success" in response_data:
                if not response_data.get("success"):
                    st.error(f"API Error: {response_data.get('error', 'Unknown error')}")
                    st.code(response_data.get('details', ''))
                    st.stop()
                
                # Convert Modal response format to expected format
                response = {
                    "Company": response_data.get("company_name"),
                    "Output Language": response_data.get("language"),
                    "Comparative Sentiment Score": {
                        "Overall Sentiment": response_data.get("sentiment"),
                        "Sentiment Distribution": response_data.get("sentiment_distribution", {
                            "Positive": 0,
                            "Negative": 0,
                            "Neutral": 0
                        }),
                        "Topic Overlap": {
                            "Common Topics": []
                        }
                    },
                    "Final Sentiment Analysis": response_data.get("comparative_analysis", ""),
                    "Summary": response_data.get("summary", ""),
                    "Articles": response_data.get("news_articles", []),
                    "News Articles": response_data.get("news_articles", []),
                    "Audio File": None,  # Will be handled separately
                    "audio_base64": response_data.get("audio_base64")  # Modal returns base64
                }
            else:
                # Local API format
                response = response_data
            
            # Display results
            st.markdown(f"<h2 class='sub-header'>Analysis Results for {response['Company']}</h2>", unsafe_allow_html=True)
            if 'Output Language' in response:
                st.info(f"📢 Audio generated in: {response['Output Language']}")
            
            # Display sentiment overview
            st.markdown("<h3 class='sub-header'>Sentiment Overview</h3>", unsafe_allow_html=True)
            
            # Get sentiment counts
            sentiment_data = response["Comparative Sentiment Score"]["Sentiment Distribution"]
            
            # Create columns for visualization
            col1, col2 = st.columns([3, 2])
            
            with col1:
                # Extract total counts
                positive_count = sentiment_data.get("Positive", 0) + sentiment_data.get("Slightly Positive", 0)
                negative_count = sentiment_data.get("Negative", 0) + sentiment_data.get("Slightly Negative", 0)
                neutral_count = sentiment_data.get("Neutral", 0)
                total_count = positive_count + negative_count + neutral_count
                
                # Show summary text
                sentiment_text = f"The company has "
                if positive_count > negative_count and positive_count > neutral_count:
                    sentiment_text += f"mostly positive coverage ({positive_count}/{total_count} positive, {negative_count}/{total_count} negative, {neutral_count}/{total_count} neutral)."
                elif negative_count > positive_count and negative_count > neutral_count:
                    sentiment_text += f"mostly negative coverage ({positive_count}/{total_count} positive, {negative_count}/{total_count} negative, {neutral_count}/{total_count} neutral)."
                else:
                    sentiment_text += f"balanced coverage ({positive_count}/{total_count} positive, {negative_count}/{total_count} negative, {neutral_count}/{total_count} neutral)."
                
                st.write(sentiment_text)
                
                # Plot sentiment distribution
                try:
                    fig = plot_sentiment_distribution(sentiment_data)
                    st.pyplot(fig)
                except Exception as e:
                    st.warning(f"Could not create sentiment chart: {str(e)}")
            
            with col2:
                # Summary of key points
                st.markdown("<h4>Key Insights</h4>", unsafe_allow_html=True)
                
                # Show final sentiment analysis
                st.write(response["Final Sentiment Analysis"])
                
                # Show common topics
                common_topics = response["Comparative Sentiment Score"]["Topic Overlap"].get("Common Topics", [])
                if common_topics:
                    st.markdown("<h4>Common Topics</h4>", unsafe_allow_html=True)
                    for topic in common_topics:
                        st.markdown(f"<span class='topic-tag'>{topic}</span>", unsafe_allow_html=True)
            
            # Display audio summary (Hindi TTS or other language)
            audio_available = (response.get("Audio") and response.get("Audio") != "Failed to generate audio") or response.get("audio_base64")
            
            if audio_available:
                language_name = response.get("Output Language", "Hindi")
                st.markdown(f"<h3 class='sub-header'>{language_name} Audio Summary</h3>", unsafe_allow_html=True)
                
                audio_message = response.get("Audio", "")
                
                if audio_message == "Failed to generate audio":
                    st.warning("Audio could not be generated. However, you can still read the text below.")
                else:
                    try:
                        # Check if Modal base64 audio is available
                        if "audio_base64" in response and response["audio_base64"]:
                            import base64
                            audio_bytes = base64.b64decode(response["audio_base64"])
                            
                            st.markdown("<div class='audio-container'>", unsafe_allow_html=True)
                            st.audio(audio_bytes, format="audio/wav")
                            st.markdown("</div>", unsafe_allow_html=True)
                            
                            # Offer download
                            st.download_button(
                                label="📥 Download Audio",
                                data=audio_bytes,
                                file_name=f"{company_name}_summary.wav",
                                mime="audio/wav"
                            )
                        else:
                            # Local API mode - get audio file from server
                            audio_file_path = response.get("_audio_file_path")
                            
                            if audio_file_path:
                                # Extract the filename
                                audio_filename = os.path.basename(audio_file_path)
                                audio_url = f"{API_BASE_URL}/api/audio/{audio_filename}"
                            else:
                                # If no path is provided, just display a message
                                st.info("Audio is available but the path was not provided.")
                                audio_url = None
                            
                            if audio_url:
                                # Attempt to download the audio file
                                audio_response = requests.get(audio_url)
                                if audio_response.status_code == 200:
                                    # Save temporarily
                                    temp_audio_path = f"temp_audio_{os.path.basename(audio_url)}"
                                    with open(temp_audio_path, "wb") as f:
                                        f.write(audio_response.content)
                                    
                                    # Play from local file
                                    st.markdown("<div class='audio-container'>", unsafe_allow_html=True)
                                    st.audio(temp_audio_path, format="audio/mp3")
                                    st.markdown("</div>", unsafe_allow_html=True)
                                    
                                    # Display audio download link
                                    st.markdown(f"<a href='{audio_url}' download='summary_audio.mp3'>📥 Download Audio</a>", unsafe_allow_html=True)
                                else:
                                    st.warning(f"Unable to load audio file (HTTP {audio_response.status_code}). You can still read the text below.")
                            else:
                                st.info("Audio summary would be available here.")
                    except Exception as e:
                        st.warning(f"Error playing audio: {str(e)}. You can still read the text below.")
                
                # Display the text summary with better formatting
                language_name = response.get("Output Language", "Hindi")
                with st.expander(f"Show {language_name} Text"):
                    text_summary = response.get("Hindi Summary") or response.get("Summary", "Text not available.")
                    
                    # Format the text for better readability
                    # Check if it's Hindi text (contains Devanagari)
                    if any('\u0900' <= char <= '\u097F' for char in text_summary):
                        paragraphs = text_summary.split("। ")
                        for paragraph in paragraphs:
                            if paragraph.strip():
                                # Add a period if it doesn't end with one
                                if not paragraph.strip().endswith("।"):
                                    paragraph += "।"
                                st.markdown(f"<p style='font-size: 16px; margin-bottom: 10px;'>{paragraph}</p>", unsafe_allow_html=True)
                    else:
                        # For non-Hindi text, split by regular periods
                        paragraphs = text_summary.split(". ")
                        for paragraph in paragraphs:
                            if paragraph.strip():
                                if not paragraph.strip().endswith("."):
                                    paragraph += "."
                                st.markdown(f"<p style='font-size: 16px; margin-bottom: 10px;'>{paragraph}</p>", unsafe_allow_html=True)
                
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
            
            # Display news articles
            st.markdown("<h3 class='sub-header'>News Articles</h3>", unsafe_allow_html=True)
            
            # Show each article in a card
            articles = response["Articles"]
            for i, article in enumerate(articles):
                with st.container():
                    st.markdown(f"<div class='article-card'>", unsafe_allow_html=True)
                    
                    # Handle both Modal and local API formats
                    title = article.get("Title") or article.get("title", "Untitled")
                    summary = article.get("Summary") or article.get("summary", "No summary available")
                    sentiment = article.get("Sentiment", "Neutral")
                    topics = article.get("Topics", [])
                    link = article.get("link")
                    date = article.get("date")
                    
                    # Article title and sentiment
                    sentiment_class = "sentiment-neutral"
                    if sentiment == "Positive" or sentiment == "Slightly Positive":
                        sentiment_class = "sentiment-positive"
                    elif sentiment == "Negative" or sentiment == "Slightly Negative":
                        sentiment_class = "sentiment-negative"
                    
                    # Display title with link if available
                    if link:
                        st.markdown(f"<h4>{i+1}. <a href='{link}' target='_blank'>{title}</a></h4>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<h4>{i+1}. {title}</h4>", unsafe_allow_html=True)
                    
                    # Show date if available
                    if date:
                        st.caption(f"📅 {date}")
                    
                    # Show sentiment if available (not in Modal simple format)
                    if article.get("Sentiment"):
                        st.markdown(f"<span class='{sentiment_class}'>{sentiment}</span>", unsafe_allow_html=True)
                    
                    # Article summary
                    st.write(summary)
                    
                    # Article topics (if available)
                    if topics:
                        for topic in topics:
                            st.markdown(f"<span class='topic-tag'>{topic}</span>", unsafe_allow_html=True)
                    
                    st.markdown("</div>", unsafe_allow_html=True)
            
            # Display comparative analysis
            st.markdown("<h3 class='sub-header'>Comparative Analysis</h3>", unsafe_allow_html=True)
            
            # Common topics
            st.markdown("<h4>Common Topics</h4>", unsafe_allow_html=True)
            common_topics = response["Comparative Sentiment Score"]["Topic Overlap"].get("Common Topics", [])
            if common_topics:
                for topic in common_topics:
                    st.markdown(f"<span class='topic-tag'>{topic}</span>", unsafe_allow_html=True)
            else:
                st.write("No common topics found across articles.")
            
            # Coverage comparison
            st.markdown("<h4>Coverage Comparison</h4>", unsafe_allow_html=True)
            comparisons = response["Comparative Sentiment Score"].get("Coverage Differences", [])
            if comparisons:
                # Show first comparison inline
                first_comparison = comparisons[0]
                st.write(first_comparison.get("Comparison", ""))
                st.markdown(f"<p class='info-text'>{first_comparison.get('Impact', '')}</p>", unsafe_allow_html=True)
            else:
                st.write("No comparative insights available.")
            
            # Display full comparison in expander
            with st.expander("View All Comparisons"):
                comparisons = response["Comparative Sentiment Score"].get("Coverage Differences", [])
                for i, comparison in enumerate(comparisons):
                    st.markdown(f"<p><strong>{i+1}.</strong> {comparison.get('Comparison', '')}</p>", unsafe_allow_html=True)
                    st.markdown(f"<p class='info-text'>{comparison.get('Impact', '')}</p>", unsafe_allow_html=True)
                    st.markdown("<hr>", unsafe_allow_html=True)
            
            # Show JSON in example format if requested
            if show_json:
                st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
                st.markdown("<h3 class='sub-header'>Example JSON Format</h3>", unsafe_allow_html=True)
                
                # Get the formatted JSON
                json_output = generate_example_output(company_name)
                
                # Display the JSON in a code block
                st.code(json_output, language="json")
                
        except requests.exceptions.HTTPError as http_err:
            if http_err.response.status_code == 404:
                st.error(f"No news articles found for {company_name}. Please try another company name.")
            elif http_err.response.status_code == 500:
                error_detail = "Unknown server error"
                try:
                    error_data = http_err.response.json()
                    if "detail" in error_data:
                        error_detail = error_data["detail"]
                except:
                    pass
                st.error(f"Server error: {error_detail}")
            else:
                st.error(f"HTTP error occurred: {http_err}")
        except requests.exceptions.ConnectionError:
            st.error("Failed to connect to the server. Please make sure the API is running.")
        except requests.exceptions.Timeout:
            st.error("Request timed out. The analysis might be taking too long to complete.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
elif analyze_button and not api_running:
    st.error("Cannot perform analysis because the API server is not running. Please check the logs.")
else:
    # Display placeholder
    st.info("Enter a company name and click 'Analyze Company News' to get started.")
    
    # Example of what the application does
    with st.expander("See Example Analysis"):
        st.write("""
        This application will provide:
        
        1. Sentiment analysis of news articles about the company
        2. Key topics mentioned in the articles
        3. Comparative analysis of different articles
        4. Hindi audio summary of the findings
        
        Companies you can try: Apple, Microsoft, Google, Amazon, Tesla, etc.
        """)