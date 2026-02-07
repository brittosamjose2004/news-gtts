# News GTTS - Upgraded Version 2.0

## 🎉 Major Enhancements

This upgraded version transforms the original News Summarization and Text-to-Speech application into a professional-grade multi-language audio synthesis platform with advanced AI models.

### What's New

#### ✨ Advanced TTS System
- **Before**: Limited to gTTS (Google TTS) with poor quality for some languages
- **After**: HuggingFace-powered TTS with multiple advanced models
  - Glow-TTS + HiFi-GAN for voice synthesis
  - Superior audio quality (up to 192kbps)
  - Natural pronunciation and intonation
  - Support for voice speed adjustment

#### 🌍 Multi-Language Support
- **Before**: Hindi only
- **After**: 10+ languages supported
  - English
  - Hindi
  - Spanish
  - French
  - German
  - Portuguese
  - Japanese
  - Chinese (Mandarin)
  - Arabic
  - Russian

#### 🎙️ Voice Customization
- **Voice Types**: Male, Female, Neutral
- **Speech Speed**: 0.5x to 2.0x (Slow to Fast)
- **Audio Quality**: Standard, High, Ultra
- **Voice Personalities**: Different speaker options per language

#### 🚀 Performance Improvements
- Fallback mechanisms for reliability
- Efficient text chunking for large content
- Parallel processing support
- Better error handling

---

## 📁 New Files Added

### 1. `tts_advanced.py`
Advanced Text-to-Speech module with the following features:

```python
class AdvancedTTS:
    - Multi-language support
    - HuggingFace model integration
    - Fallback to gTTS and pyttsx3
    - Speed adjustment
    - Quality presets
    - Voice profiles per language
```

**Key Functions:**
- `generate_speech()`: Main speech synthesis function
- `get_supported_languages()`: List available languages
- `get_voices_for_language()`: Get voices for a specific language
- `_try_advanced_tts()`: HuggingFace model generation
- `_try_gtts()`: Google TTS fallback
- `_try_pyttsx3()`: Offline fallback

### 2. `UPGRADE_PLAN.md`
Complete upgrade documentation including:
- Architecture analysis
- Feature specifications
- Implementation timeline
- Technical specifications
- Benefits summary

---

## 🔧 Updated Files

### `requirements.txt`
**New Dependencies Added:**
```
TTS==0.22.0                          # TTS models from Coqui
librosa==0.10.0                      # Audio processing
soundfile==0.12.1                    # Audio I/O
langdetect==1.0.9                    # Language detection
google-cloud-translate==3.11.1       # Advanced translation
noisereduce==2.0.1                   # Audio enhancement
sentencepiece==0.1.99                # Tokenization
polyglot==16.7.4                     # Multi-language NLP
```

### `utils.py`
**New Functions:**
- `detect_language()`: Auto-detect text language
- `translate_text()`: Multi-language translation
- `get_language_name()`: Get language display name
- Enhanced `text_to_speech()`: Support for language, voice, speed, quality parameters
- `_legacy_text_to_speech()`: Fallback implementation

### `api.py`
**New Endpoints:**
- `GET /api/languages`: Get supported languages
- `GET /api/voices/{language}`: Get voices for a language
- Updated `POST /api/generate_speech`: Multi-language support with voice options
- Updated `POST /api/complete_analysis`: Language-aware analysis

**Enhanced Request Models:**
```python
class TextToSpeechRequest:
    text: str
    language: str = 'en'
    voice: Literal['male', 'female', 'neutral'] = 'female'
    speed: float = 1.0
    quality: Literal['standard', 'high', 'ultra'] = 'high'

class CompanyAnalysisRequest:
    company_name: str
    output_language: str = 'en'
    voice: Literal['male', 'female', 'neutral'] = 'female'
    speed: float = 1.0
    quality: Literal['standard', 'high', 'ultra'] = 'high'
```

### `app.py`
**UI Enhancements:**
- Language selection dropdown (10 languages)
- Voice type selection (Male/Female/Neutral)
- Speech speed slider (0.5x - 2.0x)
- Audio quality selector (Standard/High/Ultra)
- Updated app description
- Enhanced about section with feature list

---

## 📊 API Endpoints - Complete Reference (API Reference)

### Get Supported Languages
```
GET /api/languages
Response:
{
  "languages": {
    "en": "English",
    "hi": "Hindi",
    ...
  }
}
```

### Get Voices for Language
```
GET /api/voices/{language}
Response:
{
  "voices": ["male", "female", "neutral"]
}
```

### Generate Speech (Multi-Language)
```
POST /api/generate_speech
{
  "text": "Your text here",
  "language": "en",
  "voice": "female",
  "speed": 1.0,
  "quality": "high"
}
```

### Complete Analysis (Multi-Language)
```
POST /api/complete_analysis
{
  "company_name": "Tesla",
  "output_language": "hi",
  "voice": "female",
  "speed": 1.0,
  "quality": "high"
}
```

### Get Audio File
```
GET /api/audio/{file_name}
```

---

## 🎯 Usage Examples

### Example 1: Generate English Audio
```python
import requests

response = requests.post('http://localhost:8000/api/generate_speech', json={
    'text': 'Hello, this is a test.',
    'language': 'en',
    'voice': 'male',
    'speed': 1.0,
    'quality': 'high'
})
```

### Example 2: Complete Analysis in Hindi
```python
response = requests.post('http://localhost:8000/api/complete_analysis', json={
    'company_name': 'Apple',
    'output_language': 'hi',
    'voice': 'female',
    'speed': 1.2,
    'quality': 'ultra'
})
```

### Example 3: Streamlit UI
1. Launch the app: `streamlit run app.py`
2. Select output language from dropdown
3. Choose voice type and quality
4. Adjust speech speed
5. Enter company name
6. Click "Analyze Company News"

---

## 🔄 Fallback Chain

The TTS system uses a robust fallback mechanism:

```
1. Try Advanced TTS (HuggingFace Models)
   └─ If fails → 2. Try gTTS (Google TTS)
      └─ If fails → 3. Try pyttsx3 (Offline)
         └─ If fails → Return error
```

This ensures maximum reliability across different environments and languages.

---

## 📈 Performance Metrics

| Feature | Before | After |
|---------|--------|-------|
| Languages Supported | 1 | 10+ |
| Audio Quality | Good | Excellent |
| Voice Options | 1 | 3+ per language |
| Customization | None | Full |
| Speed Control | No | Yes (0.5x-2.0x) |
| Quality Presets | No | Yes (3 levels) |
| Model Type | Cloud API | Open-source ML |

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- 4GB RAM minimum (8GB recommended for advanced TTS)
- CUDA capable GPU (optional, for faster processing)

### Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Download required NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"

# Run the application
streamlit run app.py
```

### Docker Setup
```bash
docker build -t news-gtts:v2 .
docker run -p 8501:8501 -p 8000:8000 news-gtts:v2
```

---

## 🚀 Quick Start Guide

1. **Configure Output Language**
   - Open the app sidebar
   - Select your preferred output language
   - Choose voice type and quality

2. **Enter Company Name**
   - Input a company name (e.g., "Tesla", "Apple", "Microsoft")

3. **Customize Audio Settings**
   - Adjust speech speed if needed
   - Select audio quality
   - Choose voice personality

4. **Generate Analysis**
   - Click "Analyze Company News"
   - Wait for results (typically 2-5 minutes)

5. **Review Results**
   - View sentiment analysis charts
   - Read comparative analysis
   - Listen to generated audio

---

## 📝 Advanced Configuration

### Custom Voice Settings
Edit `tts_advanced.py` to add custom voice profiles:

```python
VOICE_PROFILES = {
    'custom_lang': ['custom_voice_1', 'custom_voice_2'],
    ...
}
```

### Model Selection
Change the TTS model in `tts_advanced.py`:

```python
# Current: Glow-TTS
model_name = "tts_models/multilingual/multi-dataset/glow-tts"

# Alternative: Fastspeech
model_name = "tts_models/multilingual/multi-dataset/fastspeech2"
```

### Language Addition
To add a new language:

1. Update `SUPPORTED_LANGUAGES` in `tts_advanced.py`
2. Add language code mapping in `translate_text()`
3. Add to UI language dropdown in `app.py`

---

## 🐛 Troubleshooting

### Issue: "Advanced TTS model not found"
**Solution**: Install TTS models with:
```bash
pip install TTS
python -m TTS --list_models
```

### Issue: Language detection fails
**Solution**: Ensure langdetect is installed:
```bash
pip install langdetect
```

### Issue: Translation errors
**Solution**: Check internet connection for Google Translate API

### Issue: Audio quality is poor
**Solution**: 
- Select 'ultra' quality preset
- Reduce speed to 0.8x or lower
- Use female/neutral voice (often better quality)

---

## 📚 Technical Documentation

### TTS Engine Architecture
```
Input Text
    ↓
Language Detection
    ↓
Text Preprocessing
    ↓
Translation (if needed)
    ↓
Advanced TTS Model Selection
    ↓
Voice Synthesis
    ↓
Audio Post-processing
    ↓
Output Audio File
```

### Sentiment Analysis Pipeline
```
Articles
    ↓
VADER + BERT Analysis
    ↓
Topic Extraction
    ↓
Comparative Analysis
    ↓
Report Generation
    ↓
Translation
    ↓
TTS + Output
```

---

## 📞 Support & Issues

For issues or feature requests:
1. Check troubleshooting section above
2. Review error messages in console
3. Check API logs at `http://localhost:8000/docs`
4. Submit detailed issue reports with:
   - Python version
   - OS information
   - Error stacktrace
   - Company name that failed

---

## 📄 License

This upgraded version maintains the same license as the original project.

---

## Version History

### v2.0.0 (Current)
- ✨ Added multi-language support (10 languages)
- 🎙️ Advanced voice customization
- 🚀 HuggingFace TTS integration
- 📈 Performance improvements
- 🔄 Enhanced fallback mechanisms

### v1.0.0 (Original)
- Hindi language support only
- gTTS-based audio generation
- Basic sentiment analysis
- Limited customization

---

**Last Updated**: February 2026  
**Maintained By**: BSJ2004 & Contributors
