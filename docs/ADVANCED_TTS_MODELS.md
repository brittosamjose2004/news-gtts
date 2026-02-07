# Advanced TTS Models Documentation

## Overview

This document describes the advanced Text-to-Speech (TTS) models integrated into the News Summarization application. The system now supports 4 professional-grade TTS models with different capabilities, automatic model selection, and emotion control features.

## Version Information

- **Application Version**: 3.0
- **Last Updated**: 2024
- **Advanced Models**: Bark, XTTS v2, VITS, SpeechT5

## Supported Models

### 1. Bark (Suno AI)

**Model ID**: `suno/bark`

**Capabilities**:
- 🎭 Emotional and expressive speech synthesis
- 🎵 Prosody control for natural-sounding speech
- 👥 Multiple speaker support
- 🎨 Advanced voice characteristics

**Supported Languages**:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Polish (pl)
- Turkish (tr)
- Russian (ru)
- Dutch (nl)
- Czech (cs)
- Arabic (ar)
- Chinese (zh)
- Japanese (ja)
- Hungarian (hu)
- Korean (ko)

**Features**:
- **Emotion Control**: Supports happy, sad, angry, and neutral emotions
- **Natural Prosody**: Automatic intonation and rhythm
- **Multi-speaker**: Can synthesize different voice characteristics

**Best For**:
- Expressive speech requiring emotion
- Storytelling and narrative content
- Applications needing voice personality

**Dependencies**:
```
bark==1.0.0
transformers>=4.33.1
torch>=2.0.1
```

### 2. XTTS v2 (Coqui)

**Model ID**: `tts_models/multilingual/multi-dataset/xtts_v2`

**Capabilities**:
- 🎤 Voice cloning and replication
- 🌍 16-language support
- 🎯 High accuracy in voice matching
- ⚡ Real-time synthesis capability

**Supported Languages**:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Polish (pl)
- Turkish (tr)
- Russian (ru)
- Dutch (nl)
- Czech (cs)
- Arabic (ar)
- Chinese (zh)
- Japanese (ja)
- Hungarian (hu)
- Korean (ko)

**Features**:
- **Voice Cloning**: Can replicate voice characteristics from reference audio
- **Multi-lingual**: Extensive language coverage
- **Quality**: Professional-grade voice synthesis

**Best For**:
- Voice cloning applications
- Multi-language content with consistent voice
- Professional audio production

**Dependencies**:
```
TTS==0.22.0
torch>=2.0.1
```

### 3. VITS (Coqui - Multi-dataset)

**Model ID**: `tts_models/multilingual/multi-dataset/vits`

**Capabilities**:
- ⚡ Fast synthesis speed
- 🎯 High-quality audio output
- 🔄 Efficient processing
- 📊 Low latency

**Supported Languages**:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Portuguese (pt)
- Russian (ru)
- Chinese (zh)
- Japanese (ja)
- Arabic (ar)

**Features**:
- **Speed**: Fastest synthesis among all models
- **Quality**: Maintains high audio quality
- **Efficiency**: Low resource consumption

**Best For**:
- Real-time applications
- Batch processing of large volumes
- Resource-constrained environments

**Dependencies**:
```
TTS==0.22.0
torch>=2.0.1
```

### 4. SpeechT5 (Microsoft)

**Model ID**: `microsoft/speecht5_tts`

**Capabilities**:
- 🏆 High-quality synthesis
- 🎵 Excellent prosody control
- 🎭 Natural-sounding speech
- 🔬 Research-grade quality

**Supported Languages**:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Dutch (nl)

**Features**:
- **Quality**: Top-tier audio quality
- **Prosody**: Natural intonation and rhythm
- **Clarity**: Excellent pronunciation accuracy

**Best For**:
- Professional audio applications
- Educational content
- High-quality voice-overs

**Dependencies**:
```
transformers>=4.33.1
torch>=2.0.1
soundfile>=0.12.1
```

## Language Support Matrix

| Language | Bark | XTTS v2 | VITS | SpeechT5 | Code |
|----------|------|---------|------|----------|------|
| English | ✅ | ✅ | ✅ | ✅ | en |
| Spanish | ✅ | ✅ | ✅ | ✅ | es |
| French | ✅ | ✅ | ✅ | ✅ | fr |
| German | ✅ | ✅ | ✅ | ✅ | de |
| Portuguese | ✅ | ✅ | ✅ | ✅ | pt |
| Italian | ✅ | ✅ | ❌ | ✅ | it |
| Russian | ✅ | ✅ | ✅ | ❌ | ru |
| Chinese | ✅ | ✅ | ✅ | ❌ | zh |
| Japanese | ✅ | ✅ | ✅ | ❌ | ja |
| Arabic | ✅ | ✅ | ✅ | ❌ | ar |
| Dutch | ✅ | ✅ | ❌ | ✅ | nl |
| Polish | ✅ | ✅ | ❌ | ❌ | pl |
| Turkish | ✅ | ✅ | ❌ | ❌ | tr |
| Czech | ✅ | ✅ | ❌ | ❌ | cs |
| Hungarian | ✅ | ✅ | ❌ | ❌ | hu |
| Korean | ✅ | ✅ | ❌ | ❌ | ko |
| Hindi | ❌ | ❌ | ❌ | ❌ | hi |
| Tamil | ❌ | ❌ | ❌ | ❌ | ta |

**Note**: For Hindi and Tamil, the system automatically falls back to Glow-TTS or gTTS.

## Automatic Model Selection

The system includes intelligent automatic model selection based on language and requirements:

### Selection Priority

1. **XTTS v2**: Selected for languages with voice cloning support
2. **Bark**: Selected when emotion control is requested
3. **VITS**: Selected for fast processing requirements
4. **SpeechT5**: Selected for high-quality output
5. **Fallback**: Glow-TTS → gTTS → pyttsx3

### Code Example

```python
from tts_advanced import AdvancedTTS

# Automatic selection
tts = AdvancedTTS(language='en', model_type='auto')

# Specific model selection
tts_bark = AdvancedTTS(language='en', model_type='bark')
tts_xtts = AdvancedTTS(language='fr', model_type='xtts_v2')
tts_vits = AdvancedTTS(language='es', model_type='vits')
tts_speecht5 = AdvancedTTS(language='de', model_type='speecht5')
```

## Emotion Control

### Supported Emotions

- **Happy**: Upbeat, positive, cheerful tone
- **Sad**: Downcast, melancholic, somber tone
- **Angry**: Intense, forceful, heated tone
- **Neutral**: Balanced, even, matter-of-fact tone
- **None**: Default model behavior (no emotion modification)

### Model Support

| Model | Emotion Support |
|-------|----------------|
| Bark | ✅ Native |
| XTTS v2 | ⚠️ Limited |
| VITS | ❌ None |
| SpeechT5 | ⚠️ Limited |

### Usage Example

```python
# API call with emotion
response = requests.post("/api/complete_analysis", json={
    "company_name": "TechCorp",
    "output_language": "en",
    "emotion": "happy",
    "model_preference": "bark"
})

# Python function call
audio_file = text_to_speech(
    text="Great news for investors!",
    output_file="output.wav",
    language="en",
    emotion="happy",
    model_preference="bark"
)
```

## API Integration

### Request Parameters

```python
{
    "company_name": str,          # Company to analyze
    "output_language": str,       # Language code (en, hi, es, etc.)
    "voice": str,                 # male, female, neutral
    "speed": float,               # 0.5 to 2.0
    "quality": str,               # standard, high, ultra
    "emotion": Optional[str],     # happy, sad, angry, neutral, None
    "model_preference": str       # auto, bark, xtts_v2, vits, speecht5
}
```

### Example API Call

```python
import requests

response = requests.post(
    "http://localhost:8000/api/complete_analysis",
    json={
        "company_name": "Tesla",
        "output_language": "en",
        "voice": "female",
        "speed": 1.0,
        "quality": "high",
        "emotion": "neutral",
        "model_preference": "xtts_v2"
    },
    timeout=180
)

data = response.json()
print(f"Audio URL: {data['audio_url']}")
```

## Performance Considerations

### Model Loading Times

| Model | Initial Load | Subsequent | GPU Required |
|-------|--------------|-----------|--------------|
| Bark | 10-15s | 5-8s | Recommended |
| XTTS v2 | 8-12s | 3-5s | Recommended |
| VITS | 5-8s | 2-3s | Optional |
| SpeechT5 | 6-10s | 3-4s | Optional |

### Memory Requirements

| Model | CPU RAM | GPU VRAM |
|-------|---------|----------|
| Bark | 4-6 GB | 4-6 GB |
| XTTS v2 | 3-5 GB | 3-5 GB |
| VITS | 2-3 GB | 2-3 GB |
| SpeechT5 | 2-4 GB | 2-4 GB |

### Optimization Features

1. **Model Caching**: Loaded models are cached in memory
2. **Lazy Loading**: Models load on first use
3. **Smart Fallback**: Automatic degradation if model fails
4. **GPU Acceleration**: Automatic CUDA utilization when available

## Installation

### Full Installation

```bash
# Install all dependencies
pip install -r requirements.txt

# Verify installation
python -c "from tts_advanced import AdvancedTTS; print('Success!')"
```

### Minimal Installation (without advanced models)

```bash
# Install base dependencies only
pip install streamlit fastapi uvicorn gtts pyttsx3
```

### Model-Specific Installation

```bash
# Bark only
pip install bark transformers torch

# XTTS v2 and VITS only  
pip install TTS torch

# SpeechT5 only
pip install transformers torch soundfile
```

## Troubleshooting

### Common Issues

**Issue**: Model fails to load
```
Solution: Ensure sufficient RAM/VRAM, check torch installation
```

**Issue**: CUDA out of memory
```
Solution: Reduce batch size, use CPU mode, or select lighter model (VITS)
```

**Issue**: Slow synthesis
```
Solution: Enable GPU, use model caching, or select VITS model
```

**Issue**: Poor audio quality
```
Solution: Increase quality setting, use SpeechT5 or XTTS v2
```

### Debug Mode

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

from tts_advanced import AdvancedTTS
tts = AdvancedTTS(language='en', model_type='auto')
```

## Model Comparison Guide

### When to Use Each Model

**Use Bark when:**
- You need emotional, expressive speech
- Content requires personality or character
- Storytelling or narrative applications
- GPU is available

**Use XTTS v2 when:**
- Voice cloning is needed
- Consistent voice across languages required
- Professional audio production
- GPU is available

**Use VITS when:**
- Speed is critical
- Processing large volumes
- Real-time applications
- Limited resources

**Use SpeechT5 when:**
- Highest quality is required
- Educational or professional content
- Natural prosody is important
- Western European languages

## Advanced Configuration

### Custom Model Parameters

```python
from tts_advanced import AdvancedTTS

# Initialize with custom settings
tts = AdvancedTTS(
    language='en',
    model_type='bark',
    use_gpu=True,
    cache_dir='/path/to/cache'
)

# Generate speech with custom parameters
output = tts.generate_speech(
    text="Hello world",
    output_file="output.wav",
    speaker_id=5,  # For multi-speaker models
    emotion="happy",
    speed_factor=1.2
)
```

### Environment Variables

```bash
# Cache directory
export HF_HOME=/path/to/cache

# Force CPU mode
export CUDA_VISIBLE_DEVICES=""

# Set number of threads
export OMP_NUM_THREADS=4
```

## Future Enhancements

### Planned Features

- [ ] Custom voice training support
- [ ] Real-time streaming synthesis
- [ ] Voice style transfer
- [ ] Multi-speaker conversations
- [ ] Background music integration
- [ ] SSML (Speech Synthesis Markup Language) support

### Experimental Features

- Voice morphing between speakers
- Emotion intensity control (0-100%)
- Voice age modification
- Accent control

## References

### Model Documentation

- **Bark**: https://github.com/suno-ai/bark
- **XTTS v2**: https://docs.coqui.ai/en/latest/models/xtts.html
- **VITS**: https://github.com/jaywalnut310/vits
- **SpeechT5**: https://huggingface.co/microsoft/speecht5_tts

### Research Papers

- Bark: "Audio Generation with Bark" (Suno AI, 2023)
- XTTS: "Cross-language Text-To-Speech" (Coqui, 2023)
- VITS: "Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech" (Kim et al., 2021)
- SpeechT5: "SpeechT5: Unified-Modal Encoder-Decoder Pre-training for Spoken Language Processing" (Ao et al., 2021)

## Support

For issues, questions, or contributions:
- GitHub Issues: [Repository URL]
- Documentation: See docs/ folder
- Contact: [Support Email]

---

**Last Updated**: 2024
**Version**: 3.0
**License**: MIT
