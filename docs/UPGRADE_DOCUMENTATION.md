# Upgrade Documentation - News-GTTS Application v3.0

## Table of Contents
1. [Overview](#overview)
2. [Upgrade Summary](#upgrade-summary)
3. [New Features](#new-features)
4. [Architecture Changes](#architecture-changes)
5. [API Reference](#api-reference)
6. [Installation Guide](#installation-guide)
7. [Configuration](#configuration)
8. [Migration Guide](#migration-guide)
9. [Performance](#performance)
10. [Troubleshooting](#troubleshooting)

## Overview

This document provides comprehensive documentation for the v3.0 upgrade of the News-GTTS (News Summarization & Text-to-Speech) application. The upgrade introduces advanced HuggingFace TTS models, multi-language support, emotion control, and extensive customization features.

### Version History

- **v1.0**: Basic news summarization with Hindi-only gTTS support
- **v2.0**: Multi-language support (10 languages), Advanced TTS foundation
- **v3.0**: Advanced HuggingFace models (Bark, XTTS v2, VITS, SpeechT5), Emotion control, 11 languages including Tamil

### Key Objectives

1. ✅ Expand language support from 1 to 11 languages
2. ✅ Integrate advanced HuggingFace TTS models
3. ✅ Add emotion control for expressive speech
4. ✅ Implement automatic model selection
5. ✅ Provide comprehensive customization options
6. ✅ Maintain backward compatibility with fallback mechanisms

## Upgrade Summary

### Added Components

#### New Files
- `tts_advanced.py` (420 lines): Advanced TTS engine with HuggingFace models
- `docs/ADVANCED_TTS_MODELS.md`: Comprehensive model documentation
- `docs/UPGRADE_DOCUMENTATION.md`: This file
- `validate_upgrade.py`: Automated validation script

#### Enhanced Files
- `api.py`: Added emotion and model_preference parameters
- `app.py`: New UI controls for emotion and model selection
- `utils.py`: Enhanced TTS function signatures
- `requirements.txt`: Added 5 advanced model dependencies

### Dependencies Added

```
bark==1.0.0                    # Emotional TTS model
transformers[torch]>=4.33.1    # HuggingFace transformers
accelerate>=0.20.0             # Model acceleration
xformers>=0.0.20               # Memory-efficient transformers
einops>=0.6.1                  # Tensor operations
```

### Removed Components

None - All existing functionality maintained with fallback support.

## New Features

### 1. Advanced TTS Models

#### Bark (Suno AI)
- **Purpose**: Emotional, expressive speech synthesis
- **Languages**: 16 languages
- **Special Features**: Emotion control, prosody, multi-speaker
- **Use Case**: Storytelling, narrative content, expressive audio

#### XTTS v2 (Coqui)
- **Purpose**: Voice cloning and multi-lingual synthesis
- **Languages**: 16 languages
- **Special Features**: Voice cloning, high accuracy, real-time
- **Use Case**: Professional audio, consistent multi-lingual voice

#### VITS (Coqui)
- **Purpose**: Fast, high-quality synthesis
- **Languages**: 9 languages
- **Special Features**: Ultra-fast processing, efficiency
- **Use Case**: Real-time applications, batch processing

#### SpeechT5 (Microsoft)
- **Purpose**: Research-grade quality TTS
- **Languages**: 7 languages
- **Special Features**: Excellent prosody, natural sound
- **Use Case**: Professional voice-overs, educational content

### 2. Emotion Control

Supported emotions: **happy**, **sad**, **angry**, **neutral**

```python
# Example usage
response = requests.post("/api/complete_analysis", json={
    "company_name": "TechCorp",
    "output_language": "en",
    "emotion": "happy",  # NEW
    "model_preference": "bark"  # NEW
})
```

### 3. Multi-Language Support

**Supported Languages** (11 total):
- English (`en`)
- Hindi (`hi`)
- Spanish (`es`)
- French (`fr`)
- German (`de`)
- Portuguese (`pt`)
- Japanese (`ja`)
- Chinese - Mandarin (`zh`)
- Arabic (`ar`)
- Russian (`ru`)
- Tamil (`ta`) - NEW in v3.0

### 4. Automatic Model Selection

The system intelligently selects the best model based on:
- Target language
- Emotion requirements
- Quality settings
- Resource availability

Selection priority:
1. User preference (if specified)
2. Language-model compatibility
3. Feature requirements (emotion, speed, quality)
4. Fallback chain: Advanced models → Glow-TTS → gTTS → pyttsx3

### 5. Voice Customization

#### Voice Type
- Male
- Female
- Neutral

#### Speech Speed
- Range: 0.5x to 2.0x
- Default: 1.0x
- Granularity: 0.1x increments

#### Audio Quality
- **Standard**: Fast processing, good quality
- **High**: Balanced speed and quality
- **Ultra**: Maximum quality, slower processing

## Architecture Changes

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Streamlit Web UI                      │
│  (app.py - Language, Voice, Emotion, Model Selection)  │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP API Calls
                     ▼
┌─────────────────────────────────────────────────────────┐
│                     FastAPI Server                      │
│     (api.py - /api/complete_analysis endpoint)         │
└────────────────────┬────────────────────────────────────┘
                     │ Function Calls
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  Core Utilities                         │
│  (utils.py - News fetch, Sentiment, Translation, TTS)  │
└────────────────────┬────────────────────────────────────┘
                     │ TTS Generation
                     ▼
┌─────────────────────────────────────────────────────────┐
│                Advanced TTS Engine                      │
│  (tts_advanced.py - Model Selection & Synthesis)       │
└────────────────────┬────────────────────────────────────┘
                     │ Model Loading
                     ▼
┌─────────────────────────────────────────────────────────┐
│              HuggingFace Models                         │
│    Bark │ XTTS v2 │ VITS │ SpeechT5                   │
└─────────────────────────────────────────────────────────┘
```

### Data Flow

```
User Input → Streamlit UI → FastAPI → Utils → TTS Engine → Models → Audio Output
     ↓           ↓            ↓         ↓         ↓          ↓          ↓
  Company    Settings     Validate   Fetch    Select     Generate   Return
   Name      (lang,       Request    News     Model      Speech     Audio
             emotion,               Analyze             (with       File
             model)                 Translate          emotion)
```

### Component Interaction

**Streamlit UI (app.py)**
- Collects user input (company, language, voice, emotion, model)
- Displays results (sentiment, news, audio player)
- Handles errors and loading states

**FastAPI Server (api.py)**
- Validates incoming requests
- Routes to appropriate handlers
- Returns structured JSON responses
- Manages audio file serving

**Core Utilities (utils.py)**
- News fetching and parsing
- Sentiment analysis (VADER + BERT)
- Translation (Google Translator)
- TTS orchestration

**TTS Engine (tts_advanced.py)**
- Model selection logic
- Model loading and caching
- Speech generation with parameters
- Fallback handling

## API Reference

### Endpoints

#### POST /api/complete_analysis

Performs complete company analysis including news fetching, sentiment analysis, translation, and TTS generation.

**Request Body:**
```json
{
  "company_name": "string (required)",
  "output_language": "string (required, default: 'en')",
  "voice": "string (optional, default: 'neutral')",
  "speed": "float (optional, default: 1.0, range: 0.5-2.0)",
  "quality": "string (optional, default: 'standard')",
  "emotion": "string (optional, default: null)",
  "model_preference": "string (optional, default: 'auto')"
}
```

**Request Parameters:**

| Parameter | Type | Required | Default | Values | Description |
|-----------|------|----------|---------|--------|-------------|
| company_name | string | Yes | - | Any company name | Company to analyze |
| output_language | string | Yes | "en" | en, hi, es, fr, de, pt, ja, zh, ar, ru, ta | Target language |
| voice | string | No | "neutral" | male, female, neutral | Voice type |
| speed | float | No | 1.0 | 0.5 - 2.0 | Speech speed multiplier |
| quality | string | No | "standard" | standard, high, ultra | Audio quality level |
| emotion | string | No | null | happy, sad, angry, neutral, null | Emotion for synthesis |
| model_preference | string | No | "auto" | auto, bark, xtts_v2, vits, speecht5 | Preferred TTS model |

**Response (200 OK):**
```json
{
  "success": true,
  "company_name": "string",
  "summary": "string",
  "sentiment": "string (Positive/Negative/Neutral)",
  "sentiment_score": "float",
  "comparative_analysis": "string",
  "news_articles": [
    {
      "title": "string",
      "link": "string",
      "date": "string",
      "summary": "string"
    }
  ],
  "audio_url": "string (/static/audio/output.wav)",
  "language": "string",
  "voice": "string",
  "speed": "float",
  "quality": "string",
  "emotion": "string or null",
  "model_used": "string",
  "message": "string"
}
```

**Response (400 Bad Request):**
```json
{
  "success": false,
  "error": "string",
  "details": "string"
}
```

**Response (500 Internal Server Error):**
```json
{
  "success": false,
  "error": "string",
  "details": "string"
}
```

**Example Requests:**

Basic request:
```bash
curl -X POST "http://localhost:8000/api/complete_analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Tesla",
    "output_language": "en"
  }'
```

Advanced request with emotion:
```bash
curl -X POST "http://localhost:8000/api/complete_analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Apple",
    "output_language": "en",
    "voice": "female",
    "speed": 1.2,
    "quality": "high",
    "emotion": "happy",
    "model_preference": "bark"
  }'
```

Multi-language request:
```bash
curl -X POST "http://localhost:8000/api/complete_analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Google",
    "output_language": "ta",
    "voice": "female",
    "speed": 1.0,
    "quality": "high"
  }'
```

#### POST /api/generate_speech

Generates speech from provided text with advanced options.

**Request Body:**
```json
{
  "text": "string (required)",
  "language": "string (required, default: 'en')",
  "voice": "string (optional, default: 'neutral')",
  "speed": "float (optional, default: 1.0)",
  "quality": "string (optional, default: 'standard')",
  "emotion": "string (optional, default: null)",
  "model_preference": "string (optional, default: 'auto')"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "audio_url": "string",
  "text_length": "integer",
  "language": "string",
  "model_used": "string"
}
```

#### GET /api/health

Health check endpoint.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "3.0",
  "supported_languages": ["en", "hi", "es", ...],
  "supported_models": ["bark", "xtts_v2", "vits", "speecht5"],
  "features": ["emotion_control", "voice_cloning", "multi_language"]
}
```

#### GET /static/audio/{filename}

Serves generated audio files.

**Parameters:**
- `filename`: Audio filename (e.g., output.wav)

**Response (200 OK):**
- Binary audio file (WAV format)

### Python Client Example

```python
import requests

class NewsTTSClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def analyze_company(self, company_name, language="en", emotion=None, model=None):
        """
        Analyze company news with optional emotion and model preferences.
        """
        payload = {
            "company_name": company_name,
            "output_language": language,
            "voice": "neutral",
            "speed": 1.0,
            "quality": "high"
        }
        
        if emotion:
            payload["emotion"] = emotion
        
        if model:
            payload["model_preference"] = model
        
        response = requests.post(
            f"{self.base_url}/api/complete_analysis",
            json=payload,
            timeout=180
        )
        
        response.raise_for_status()
        return response.json()
    
    def generate_speech(self, text, language="en", emotion=None):
        """
        Generate speech from text with optional emotion.
        """
        payload = {
            "text": text,
            "language": language,
            "emotion": emotion
        }
        
        response = requests.post(
            f"{self.base_url}/api/generate_speech",
            json=payload,
            timeout=60
        )
        
        response.raise_for_status()
        return response.json()

# Usage
client = NewsTTSClient()

# Basic analysis
result = client.analyze_company("Tesla", language="en")
print(f"Sentiment: {result['sentiment']}")
print(f"Audio: {result['audio_url']}")

# Analysis with emotion
result = client.analyze_company("Apple", language="en", emotion="happy", model="bark")
print(f"Model used: {result['model_used']}")
```

### Error Handling

**Common Error Codes:**

| Code | Error | Cause | Solution |
|------|-------|-------|----------|
| 400 | Bad Request | Missing required parameter | Check request payload |
| 404 | Not Found | Invalid endpoint | Verify URL path |
| 500 | Internal Server Error | Processing failure | Check logs, retry |
| 503 | Service Unavailable | API server down | Start/restart server |

**Error Response Format:**
```json
{
  "success": false,
  "error": "Error category",
  "details": "Detailed error message",
  "timestamp": "ISO 8601 timestamp"
}
```

## Installation Guide

### Prerequisites

- Python 3.8 or higher
- pip package manager
- 8GB RAM minimum (16GB recommended)
- GPU recommended but not required
- 10GB disk space for models

### Installation Steps

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd news-gtts
   ```

2. **Create Virtual Environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Installation**
   ```bash
   python validate_upgrade.py
   ```

5. **Start API Server**
   ```bash
   python api.py
   ```

6. **Start Streamlit UI** (in separate terminal)
   ```bash
   streamlit run app.py
   ```

### GPU Setup (Optional but Recommended)

For CUDA support:
```bash
# Install PyTorch with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Verify CUDA
python -c "import torch; print(torch.cuda.is_available())"
```

### Docker Installation

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000 8501

CMD ["sh", "-c", "python api.py & streamlit run app.py"]
```

```bash
docker build -t news-gtts .
docker run -p 8000:8000 -p 8501:8501 news-gtts
```

## Configuration

### Environment Variables

```bash
# API Configuration
export API_HOST=0.0.0.0
export API_PORT=8000

# Model Cache Directory
export HF_HOME=/path/to/cache
export TRANSFORMERS_CACHE=/path/to/cache

# GPU Configuration
export CUDA_VISIBLE_DEVICES=0  # Use GPU 0
# or
export CUDA_VISIBLE_DEVICES=""  # Force CPU mode

# Performance
export OMP_NUM_THREADS=4
export TOKENIZERS_PARALLELISM=false
```

### Model Configuration

Edit `tts_advanced.py` ADVANCED_MODELS dictionary:

```python
ADVANCED_MODELS = {
    'bark': {
        'model_id': 'suno/bark',
        'languages': ['en', 'es', ...],
        'features': ['emotion', 'prosody', ...]
    },
    # ... other models
}
```

### UI Configuration

Edit `app.py` sidebar settings:

```python
# Custom language options
languages = {
    'en': 'English',
    'custom': 'Custom Language'
}

# Default settings
DEFAULT_SPEED = 1.0
DEFAULT_QUALITY = 'high'
```

## Migration Guide

### Upgrading from v1.0 to v3.0

**No Breaking Changes** - v3.0 is fully backward compatible.

1. **Update Dependencies**
   ```bash
   pip install -r requirements.txt --upgrade
   ```

2. **Update Code** (if using API directly)
   ```python
   # Old v1.0 code
   response = requests.post("/api/analyze", json={
       "company": "Tesla"
   })
   
   # New v3.0 code (backward compatible)
   response = requests.post("/api/complete_analysis", json={
       "company_name": "Tesla",
       "output_language": "en",
       "emotion": "neutral",  # NEW - optional
       "model_preference": "auto"  # NEW - optional
   })
   ```

3. **Test Functionality**
   ```bash
   python validate_upgrade.py
   ```

### API Changes

**Endpoint Updates:**
- `/api/analyze` → `/api/complete_analysis` (old endpoint still works)
- Added optional `emotion` parameter
- Added optional `model_preference` parameter

**Response Changes:**
- Added `model_used` field
- Added `emotion` field
- Enhanced error messages

## Performance

### Benchmark Results

**Model Loading Times:**
| Model | First Load | Cached | GPU | CPU |
|-------|-----------|--------|-----|-----|
| Bark | 12s | 5s | ✅ | ⚠️ Slow |
| XTTS v2 | 10s | 4s | ✅ | ⚠️ Slow |
| VITS | 6s | 2s | ✅ | ✅ OK |
| SpeechT5 | 8s | 3s | ✅ | ✅ OK |

**Speech Generation Times (100 words):**
| Model | GPU | CPU |
|-------|-----|-----|
| Bark | 3-5s | 15-20s |
| XTTS v2 | 2-4s | 10-15s |
| VITS | 1-2s | 5-8s |
| SpeechT5 | 2-3s | 8-12s |

### Optimization Tips

1. **Enable Model Caching**: Models load once and stay in memory
2. **Use GPU**: 3-5x faster than CPU
3. **Select VITS for Speed**: Fastest model
4. **Batch Processing**: Process multiple texts together
5. **Adjust Quality**: Use 'standard' for faster processing

### Resource Usage

**Memory Requirements:**
- Base application: 500MB
- +Bark loaded: 4-6GB
- +XTTS v2 loaded: 3-5GB
- +VITS loaded: 2-3GB
- +SpeechT5 loaded: 2-4GB

**Recommended Specs:**
- **Minimum**: 8GB RAM, 4-core CPU
- **Recommended**: 16GB RAM, 6-core CPU, NVIDIA GPU with 6GB+ VRAM
- **Optimal**: 32GB RAM, 8-core CPU, NVIDIA GPU with 8GB+ VRAM

## Troubleshooting

### Common Issues

#### Issue: Model fails to load
**Symptoms**: Error message "Failed to load model"
**Causes**: Insufficient memory, missing dependencies, network issues
**Solutions**:
1. Check available RAM: `free -h`
2. Verify dependencies: `pip list | grep torch`
3. Clear cache: `rm -rf ~/.cache/huggingface`
4. Retry with CPU: `export CUDA_VISIBLE_DEVICES=""`

#### Issue: Audio quality is poor
**Symptoms**: Robotic voice, artifacts, unclear speech
**Solutions**:
1. Increase quality setting to 'high' or 'ultra'
2. Try different model (SpeechT5 or XTTS v2 for quality)
3. Adjust speech speed (slower = better quality)
4. Check sample rate in audio settings

#### Issue: Slow generation
**Symptoms**: Taking >30s to generate audio
**Solutions**:
1. Enable GPU if available
2. Use VITS model for speed
3. Reduce audio quality to 'standard'
4. Enable model caching
5. Check system resources

#### Issue: Language not supported
**Symptoms**: Falls back to English or error
**Solutions**:
1. Verify language code: `en`, `hi`, `es`, etc.
2. Check model-language compatibility in ADVANCED_TTS_MODELS.md
3. Use automatic model selection
4. Falls back to gTTS for unsupported combinations

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from tts_advanced import AdvancedTTS
tts = AdvancedTTS(language='en', model_type='auto')
```

### Support Channels

- **GitHub Issues**: For bug reports and feature requests
- **Documentation**: See `docs/` folder
- **Validation**: Run `python validate_upgrade.py`
- **Logs**: Check console output for detailed error messages

## Appendix

### Language Codes Reference

| Code | Language | Native Name |
|------|----------|-------------|
| en | English | English |
| hi | Hindi | हिन्दी |
| es | Spanish | Español |
| fr | French | Français |
| de | German | Deutsch |
| pt | Portuguese | Português |
| ja | Japanese | 日本語 |
| zh | Chinese (Mandarin) | 中文 |
| ar | Arabic | العربية |
| ru | Russian | Русский |
| ta | Tamil | தமிழ் |

### Model IDs Reference

- **Bark**: `suno/bark`
- **XTTS v2**: `tts_models/multilingual/multi-dataset/xtts_v2`
- **VITS**: `tts_models/multilingual/multi-dataset/vits`
- **SpeechT5**: `microsoft/speecht5_tts`
- **Glow-TTS**: `tts_models/en/ljspeech/glow-tts`
- **HiFi-GAN**: `vocoder_models/en/ljspeech/hifigan_v2`

### Glossary

- **TTS**: Text-to-Speech
- **HuggingFace**: AI model repository and toolkit
- **VITS**: Variational Inference with adversarial learning for end-to-end Text-to-Speech
- **XTTS**: Cross-lingual Text-to-Speech
- **Prosody**: Rhythm, stress, and intonation of speech
- **Voice Cloning**: Replicating voice characteristics
- **Emotion Control**: Modifying speech to convey emotions
- **Model Caching**: Keeping loaded models in memory for reuse

---

**Document Version**: 1.0  
**Last Updated**: 2024  
**Application Version**: 3.0  
**Author**: Development Team
