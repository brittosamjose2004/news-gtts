#!/bin/bash
# NEWS-GTTS QUICK START SCRIPT
# This script helps you get started with the upgraded News Summarization & TTS application

echo "================================================"
echo "    NEWS-GTTS v2.0 - QUICK START GUIDE"
echo "================================================"
echo ""

# Check Python version
echo "✓ Checking Python version..."
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "  ✅ $python_version"
else
    echo "  ❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo ""
echo "✓ Checking pip..."
if command -v pip3 &> /dev/null; then
    echo "  ✅ pip3 found"
else
    echo "  ❌ pip3 not found"
    exit 1
fi

echo ""
echo "================================================"
echo "INSTALLATION OPTIONS"
echo "================================================"
echo ""
echo "1. GUIDED INSTALLATION (Recommended)"
echo "   - Installs dependencies"
echo "   - Downloads required data"
echo "   - Starts the application"
echo ""
echo "2. MANUAL INSTALLATION"
echo "   - Manual pip install"
echo "   - Manual data download"
echo ""
echo "3. DOCKER INSTALLATION"
echo "   - Use Docker container"
echo "   - No local dependencies"
echo ""
echo "4. SKIP & RUN (Assumes already installed)"
echo ""

# Uncomment below to make script interactive
# read -p "Choose option (1-4): " choice
# 
# case $choice in
#   1)
#     echo ""
#     echo "Installing dependencies..."
#     pip3 install -r requirements.txt
#     
#     echo ""
#     echo "Downloading NLTK data..."
#     python3 -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
#     
#     echo ""
#     echo "Starting application..."
#     streamlit run app.py
#     ;;
#   2)
#     echo "Manual installation mode"
#     ;;
#   3)
#     echo "Docker setup"
#     docker build -t news-gtts:v2 .
#     docker run -p 8501:8501 -p 8000:8000 news-gtts:v2
#     ;;
#   *)
#     echo "Skipping installation"
#     ;;
# esac

echo ""
echo "================================================"
echo "QUICK START COMMANDS"
echo "================================================"
echo ""
echo "# Install dependencies:"
echo "pip install -r requirements.txt"
echo ""
echo "# Download required data:"
echo "python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords')\""
echo ""
echo "# Run the Streamlit application:"
echo "streamlit run app.py"
echo ""
echo "# In another terminal, test the API:"
echo "curl http://localhost:8000/docs"
echo ""

echo "================================================"
echo "FEATURES AVAILABLE"
echo "================================================"
echo ""
echo "✨ Multi-Language Support:"
echo "   English, Hindi, Spanish, French, German,"
echo "   Portuguese, Japanese, Chinese, Arabic, Russian"
echo ""
echo "🎙️ Voice Customization:"
echo "   Male/Female/Neutral voices with speed control"
echo ""
echo "📊 Advanced Analysis:"
echo "   Sentiment analysis, topic extraction, comparisons"
echo ""
echo "📱 User Interface:"
echo "   Intuitive Streamlit web interface"
echo ""
echo "📡 REST API:"
echo "   FastAPI backend with full documentation"
echo ""

echo "================================================"
echo "FIRST RUN CHECKLIST"
echo "================================================"
echo ""
echo "[ ] Install dependencies with pip"
echo "[ ] Download NLTK data"
echo "[ ] Start the application"
echo "[ ] Open browser to: http://localhost:8501"
echo "[ ] Select your preferred language"
echo "[ ] Choose voice and quality settings"
echo "[ ] Enter a company name (e.g., 'Tesla')"
echo "[ ] Click 'Analyze Company News'"
echo "[ ] Wait for analysis to complete"
echo "[ ] Listen to generated audio"
echo ""

echo "================================================"
echo "TROUBLESHOOTING"
echo "================================================"
echo ""
echo "Issue: Port 8501 already in use"
echo "Solution: streamlit run app.py --server.port 8502"
echo ""
echo "Issue: TTS model not found"
echo "Solution: pip install TTS"
echo ""
echo "Issue: Language detection fails"
echo "Solution: pip install langdetect"
echo ""
echo "Issue: gTTS cannot download"
echo "Solution: Check internet connection and try again"
echo ""

echo "================================================"
echo "API ENDPOINTS"
echo "================================================"
echo ""
echo "GET /                             - Health check"
echo "GET /api/languages                - List supported languages"
echo "GET /api/voices/{language}        - Get voices for a language"
echo "POST /api/get_news                - Fetch news for company"
echo "POST /api/generate_speech         - Generate speech (multi-language)"
echo "POST /api/analyze_sentiment       - Analyze sentiment"
echo "POST /api/complete_analysis       - Full company analysis"
echo "GET /api/audio/{filename}         - Download audio file"
echo "GET /docs                         - Auto-generated API documentation"
echo ""

echo "================================================"
echo "NEXT STEPS"
echo "================================================"
echo ""
echo "1. Read UPGRADE_DOCUMENTATION.md for detailed features"
echo "2. Check README.md for complete installation guide"
echo "3. Review API documentation at http://localhost:8000/docs"
echo "4. Explore advanced features with different settings"
echo "5. Check logs for any issues"
echo ""

echo "✅ You are ready to use NEWS-GTTS v2.0!"
echo ""
echo "For more information, visit:"
echo "https://huggingface.co/spaces/BSJ2004/news"
echo ""
echo "================================================"
