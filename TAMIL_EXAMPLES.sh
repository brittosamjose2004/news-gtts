#!/bin/bash
# TAMIL AUDIO GENERATION EXAMPLES
# Usage examples for the new Tamil language support

echo "=========================================="
echo "TAMIL LANGUAGE SUPPORT - QUICK EXAMPLES"
echo "=========================================="
echo ""

echo "🎙️ EXAMPLE 1: Generate Tamil Speech via curl"
echo "-------------------------------------------"
echo ""
echo "# Generate speech in Tamil"
echo 'curl -X POST "http://localhost:8000/api/generate_speech" \'
echo '  -H "Content-Type: application/json" \'
echo '  -d '"'"'{
  "text": "நாம் வெற்றி பெறுவோம்",
  "language": "ta",
  "voice": "female",
  "speed": 1.0,
  "quality": "high"
}'"'"''
echo ""

echo "🎙️ EXAMPLE 2: Analyze Company News in Tamil"
echo "---------------------------------------------"
echo ""
echo "# Company analysis with Tamil output"
echo 'curl -X POST "http://localhost:8000/api/complete_analysis" \'
echo '  -H "Content-Type: application/json" \'
echo '  -d '"'"'{
  "company_name": "Infosys",
  "output_language": "ta",
  "voice": "female",
  "speed": 1.0,
  "quality": "high"
}'"'"''
echo ""

echo "🎙️ EXAMPLE 3: Discover Available Tamil Voices"
echo "-----------------------------------------------"
echo ""
echo "# Get available voices for Tamil"
echo 'curl "http://localhost:8000/api/voices/ta"'
echo ""
echo "Response:"
echo '{"voices": ["male", "female", "neutral"]}'
echo ""

echo "🎙️ EXAMPLE 4: Python Script Example"
echo "------------------------------------"
echo ""
echo "import requests"
echo ""
echo "# Generate Tamil speech"
echo "response = requests.post("
echo '  "http://localhost:8000/api/generate_speech",'
echo "  json={"
echo '    "text": "தமிழ் மொழி ஆதரவு பெறுந்தது",'
echo '    "language": "ta",'
echo '    "voice": "female",'
echo '    "speed": 1.0,'
echo '    "quality": "high"'
echo "  }"
echo ")"
echo ""
echo "audio_file = response.json()['audio_file']"
echo 'print(f"Tamil audio: {audio_file}")'
echo ""

echo "🎙️ EXAMPLE 5: Streamlit UI Usage"
echo "-----------------------------------"
echo ""
echo "1. Run: streamlit run app.py"
echo "2. In sidebar, select: Tamil"
echo "3. Choose voice: Female (for clarity)"
echo "4. Set speed: 1.0x (normal)"
echo "5. Set quality: High"
echo "6. Enter company: Infosys (or any company)"
echo "7. Click: Analyze Company News"
echo "8. Listen to Tamil audio with analysis!"
echo ""

echo "📝 TAMIL SAMPLE TEXTS"
echo "---------------------"
echo ""
echo "Text 1: நாம் வெற்றி பெறுவோம்"
echo "Translation: We will succeed"
echo ""
echo "Text 2: தமிழ் மொழி பழமையான மொழி"
echo "Translation: Tamil is an ancient language"
echo ""
echo "Text 3: நிறுவனப் பகுப்பாய்வு"
echo "Translation: Company analysis"
echo ""

echo "=========================================="
echo "✅ TAMIL SUPPORT IS READY!"
echo "=========================================="
echo ""
echo "First run these commands:"
echo ""
echo "1. Install dependencies:"
echo "   pip install -r requirements.txt"
echo ""
echo "2. Download NLTK data:"
echo "   python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords')\""
echo ""
echo "3. Start the app:"
echo "   streamlit run app.py"
echo ""
echo "4. Or start just the API:"
echo "   python api.py"
echo ""
echo "5. Try one of the examples above!"
echo ""
echo "=========================================="
