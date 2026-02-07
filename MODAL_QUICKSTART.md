# 🚀 Quick Start: Deploy to Modal.com

This guide will help you deploy your News-GTTS API to Modal's serverless platform in minutes.

## ✅ Prerequisites

- Python 3.8+
- Modal account (free tier available)
- Your code repository

## 📦 Step 1: Install Modal CLI

```bash
pip install modal
```

## 🔐 Step 2: Authenticate

```bash
modal token new
```

This opens your browser for authentication. Follow the prompts.

## 🚀 Step 3: Deploy

```bash
# From your project directory
cd /workspaces/news-gtts

# Deploy to Modal
modal deploy modal_deploy.py
```

**Expected Output:**
```
✓ Initialized. View run at https://modal.com/...
✓ Creating objects...
✓ Created web function complete_analysis => https://yourapp--complete-analysis.modal.run
✓ Created web function generate_speech => https://yourapp--generate-speech.modal.run
✓ Created web function health => https://yourapp--health.modal.run
✓ Created web function get_languages => https://yourapp--get-languages.modal.run
✓ App deployed successfully!
```

## 📝 Step 4: Update Configuration

Copy your endpoint URLs from the deployment output and update `config.json`:

```json
{
  "api_mode": "modal",
  "deployment": {
    "modal": {
      "enabled": true,
      "base_url": "https://yourapp.modal.run",
      "endpoints": {
        "complete_analysis": "https://yourapp--complete-analysis.modal.run",
        "generate_speech": "https://yourapp--generate-speech.modal.run",
        "health": "https://yourapp--health.modal.run",
        "get_languages": "https://yourapp--get-languages.modal.run"
      }
    }
  }
}
```

**Important:** Replace `yourapp` with your actual Modal app URL!

## 🧪 Step 5: Test Your Deployment

```bash
python test_modal_api.py
```

Expected output:
```
✅ Health check passed!
✅ Analysis completed successfully!
🎉 All tests passed!
```

## 🎨 Step 6: Run Streamlit UI

```bash
streamlit run app.py
```

Your UI will now use Modal's serverless API! Look for:
- 🌐 **API Mode**: Modal Serverless indicator in the app

## 🎯 Quick Test Commands

### Test with curl

```bash
# Health check
curl https://yourapp--health.modal.run

# Complete analysis
curl -X POST https://yourapp--complete-analysis.modal.run \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Tesla",
    "output_language": "en",
    "voice": "neutral",
    "speed": 1.0,
    "quality": "high",
    "emotion": "happy",
    "model_preference": "bark"
  }'
```

### Test with Python

```python
import requests

url = "https://yourapp--complete-analysis.modal.run"
data = {
    "company_name": "Apple",
    "output_language": "en",
    "voice": "female",
    "speed": 1.0,
    "quality": "high"
}

response = requests.post(url, json=data)
print(response.json())
```

## 🔄 Switch Back to Local

Edit `config.json`:
```json
{
  "api_mode": "local",
  ...
}
```

Restart Streamlit:
```bash
streamlit run app.py
```

## 💰 Pricing Info

**Modal Free Tier Includes:**
- $30/month in credits
- Enough for ~1000 analysis requests
- Automatic scaling
- No credit card required initially

## 🐛 Troubleshooting

### "modal: command not found"
```bash
pip install --upgrade modal
```

### "Token expired"
```bash
modal token new
```

### "Deployment failed"
Check logs:
```bash
modal app logs news-gtts-api
```

### "Cold start slowness"
First request takes 5-10s as models load. Subsequent requests are fast.
Consider keeping warm (costs extra):
```python
@app.function(keep_warm=1)  # In modal_deploy.py
```

## 📚 Learn More

- Full deployment guide: `MODAL_DEPLOYMENT_GUIDE.md`
- Modal documentation: https://modal.com/docs
- Configuration options: `config.json`

## 🎉 You're Done!

Your News-GTTS API is now running on Modal's serverless infrastructure with:
- ✅ Automatic scaling
- ✅ GPU acceleration
- ✅ Pay-per-use pricing  
- ✅ No server management

**Next Steps:**
- Share your Modal endpoint URL
- Monitor usage in Modal dashboard
- Customize GPU types in `modal_deploy.py`
- Set up CI/CD for auto-deployment

---

**Questions?** Check `MODAL_DEPLOYMENT_GUIDE.md` for detailed information!
