# News GTTS Upgrade Plan

## Current Architecture Analysis

### Existing Components
1. **Frontend**: Streamlit UI (app.py & app_spaces.py)
2. **Backend**: FastAPI server (api.py)
3. **Utils**: Core logic (utils.py)
4. **Capabilities**:
   - News extraction from multiple sources
   - VADER + BERT multilingual sentiment analysis
   - Comparative article analysis
   - Hindi translation (Google Translator)
   - Text-to-Speech: gTTS (with pyttsx3 fallback) - Hindi only

### Current Limitations
❌ Hindi language only  
❌ Basic TTS quality (gTTS)  
❌ No voice customization options  
❌ Limited language support  
❌ No advanced voice models  

---

## Proposed Upgrades

### 1. Advanced TTS System (Priority 1)
**Replace**: gTTS/pyttsx3 with HuggingFace advanced models
**Options**:
- **Kokoro TTS**: High-quality, multi-language voices
- **Microsoft TTS Models**: Official models on HF
- **OpenVoice**: Multi-speaker, multi-lingual
- **SpeechT5**: Flexible speech synthesis

**Benefits**:
✅ Better audio quality  
✅ Multiple voice options  
✅ Natural pronunciation  
✅ Accent/style control  

### 2. Multi-Language Support (Priority 1)
**Add support for**:
- English, Hindi, Spanish, French, German, Portuguese, Japanese, Chinese, Arabic
- Automatic language detection
- Language selection in UI

**Implementation**:
- Multi-language sentiment analysis (already using multilingual BERT)
- Language-aware text processing
- Country/region-specific audio output

### 3. Enhanced Features (Priority 2)
- **Voice Options**: Male/Female/Neutral voices per language
- **Speech Rate Control**: Slow/Normal/Fast pacing
- **Tone Options**: Formal/Casual/Narrative
- **Audio Quality Presets**: Standard/High/Ultra
- **Speaker Personality**: Different voice personalities

### 4. Model Integration (Priority 2)
- HuggingFace Model Hub integration
- Voice cloning capabilities
- Custom voice training (optional)

---

## Implementation Steps

### Step 1: Update Dependencies
- Add HuggingFace TTS models
- Add language processing libraries
- Audio processing enhancements

### Step 2: Create Enhanced TTS Module
- New `tts_advanced.py` module
- Support multiple TTS backends
- Language-aware processing

### Step 3: Update Translation System
- Extend beyond Hindi
- Implement multi-language translation
- Auto-detect output language preferences

### Step 4: Backend API Updates
- New `/api/generate_speech` with language parameter
- Voice/speaker options endpoint
- Available voices endpoint

### Step 5: Frontend UI Updates
- Language selection dropdown
- Voice selection
- Speech rate slider
- Quality preset selector

### Step 6: Testing & Optimization
- Test each language
- Verify audio quality
- Performance optimization
- Error handling

---

## Technical Specifications

### TTS Model: Kokoro TTS (Recommended)
```
Model: "kokoro-v0_19.pth"
Languages: 100+ languages
Features:
- High quality audio
- Multiple voices per language
- Speed control
- Pitch control
```

### Supported Languages
```
Tier-1: English, Hindi, Spanish, French, German, Portuguese
Tier-2: Japanese, Chinese (Mandarin/Cantonese), Arabic, Russian
Tier-3: Italian, Dutch, Polish, Turkish, Korean
```

### API Structure
```
POST /api/generate_speech
{
  "text": "string",
  "language": "en|hi|es|fr|de|pt|ja|zh|ar|ru",
  "speaker": "male_1|female_1|neutral_1",
  "speed": 0.5-2.0,
  "quality": "standard|high|ultra"
}
```

---

## Benefits Summary

| Feature | Current | After Upgrade |
|---------|---------|----------------|
| Languages | 1 (Hindi) | 10+ |
| TTS Quality | Basic | Advanced |
| Voice Options | 1 | Multiple per language |
| Speed Control | No | Yes |
| Speaker Options | No | Yes |
| Audio Quality | 128kbps | Up to 192kbps |
| Customization | None | Full |

---

## Timeline Estimate
- Total implementation: 2-4 hours
- Testing: 1 hour
- Documentation: 30 minutes
