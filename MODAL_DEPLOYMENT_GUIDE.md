# Modal.com Deployment Guide

## Prerequisites

1. **Install Modal**
   ```bash
   pip install modal
   ```

2. **Create Modal Account**
   - Go to [modal.com](https://modal.com)
   - Sign up for a free account
   - You get generous free credits to start

3. **Authenticate Modal**
   ```bash
   modal token new
   ```
   This will open a browser and authenticate your CLI.

## Deployment Steps

### Step 1: Deploy to Modal

```bash
# From your project directory
cd /workspaces/news-gtts

# Deploy the app
modal deploy modal_deploy.py
```

This will:
- Build the container image with all dependencies
- Deploy your endpoints to Modal's infrastructure
- Give you HTTPS URLs for each endpoint

### Step 2: Get Your Endpoint URLs

After deployment, Modal will display URLs like:
```
✓ Created web function complete_analysis => https://yourapp--complete-analysis.modal.run
✓ Created web function generate_speech => https://yourapp--generate-speech.modal.run
✓ Created web function health => https://yourapp--health.modal.run
✓ Created web function get_languages => https://yourapp--get-languages.modal.run
```

### Step 3: Copy Your API URL

Copy the base URL (the part before the function name), for example:
```
https://yourapp.modal.run
```

Or copy individual endpoint URLs.

### Step 4: Configure Streamlit App

Edit `app.py` and update the API endpoint:

```python
# Replace this line:
API_BASE_URL = "http://localhost:8000"

# With your Modal URL:
API_BASE_URL = "https://yourapp.modal.run"
```

Or use the configuration file approach (see below).

### Step 5: Update Configuration File

Create or edit `config.json`:

```json
{
    "api_mode": "modal",
    "modal_url": "https://yourapp.modal.run",
    "local_url": "http://localhost:8000"
}
```

### Step 6: Run Streamlit UI

```bash
streamlit run app.py
```

The UI will now call your Modal endpoints instead of local API!

## Configuration Options

### Option 1: Direct URL in app.py

```python
# At the top of app.py
USE_MODAL = True
MODAL_BASE_URL = "https://yourapp.modal.run"
LOCAL_BASE_URL = "http://localhost:8000"

API_BASE_URL = MODAL_BASE_URL if USE_MODAL else LOCAL_BASE_URL
```

### Option 2: Environment Variable

```bash
# Set environment variable
export MODAL_API_URL="https://yourapp.modal.run"

# Run streamlit
streamlit run app.py
```

In app.py:
```python
import os
API_BASE_URL = os.getenv("MODAL_API_URL", "http://localhost:8000")
```

### Option 3: Config File (Recommended)

Create `config.json`:
```json
{
    "api_mode": "modal",
    "modal_endpoints": {
        "complete_analysis": "https://yourapp--complete-analysis.modal.run",
        "generate_speech": "https://yourapp--generate-speech.modal.run",
        "health": "https://yourapp--health.modal.run",
        "get_languages": "https://yourapp--get-languages.modal.run"
    }
}
```

## Testing Your Deployment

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
    "quality": "high"
  }'
```

### Test with Python

```python
import requests
import json

url = "https://yourapp--complete-analysis.modal.run"

data = {
    "company_name": "Apple",
    "output_language": "en",
    "voice": "female",
    "speed": 1.0,
    "quality": "high",
    "emotion": "happy",
    "model_preference": "bark"
}

response = requests.post(url, json=data)
result = response.json()

print(f"Success: {result['success']}")
print(f"Sentiment: {result.get('sentiment')}")
print(f"Audio available: {'audio_base64' in result}")
```

## Modal Features & Benefits

### 1. Serverless Infrastructure
- Pay only for compute time used
- Automatic scaling
- No server maintenance

### 2. GPU Support
- T4 GPUs for fast TTS inference
- Automatic model caching
- Optimized for ML workloads

### 3. Cost Efficiency
```
Free tier includes:
- $30/month in credits
- Generous CPU/GPU hours
- Unlimited deployments
```

### 4. Performance
- Cold start: ~5-10 seconds (first request)
- Warm requests: <1 second overhead
- Global CDN for fast access

## Advanced Configuration

### Custom GPU Selection

In `modal_deploy.py`, change GPU type:

```python
@app.function(
    gpu="A10G",  # Options: T4, A10G, A100
    # ...
)
```

GPU Options:
- **T4**: Good balance, $0.60/hr
- **A10G**: Faster, $1.10/hr  
- **A100**: Fastest, $4.00/hr

### Adjust Timeout

```python
@app.function(
    timeout=600,  # 10 minutes (in seconds)
    # ...
)
```

### Add Secrets

For HuggingFace tokens or API keys:

1. Create secret in Modal dashboard
2. Reference in code:
```python
@app.function(
    secrets=[modal.Secret.from_name("my-secret")]
)
```

### Volume Storage

Models and audio files are persisted in volumes:
```python
volumes={
    "/cache": model_cache,  # TTS models cached here
    "/audio": audio_volume   # Generated audio stored here
}
```

## Monitoring & Logs

### View Logs

```bash
# Stream logs in real-time
modal app logs news-gtts-api

# View specific function logs
modal function logs news-gtts-api.complete_analysis
```

### Check App Status

```bash
modal app list
```

### View Costs

Check your Modal dashboard:
- Go to modal.com/dashboard
- View usage and costs
- Set budget alerts

## Troubleshooting

### Issue: Deployment fails

**Solution**: Check Modal token
```bash
modal token new  # Re-authenticate
```

### Issue: Endpoint returns 500 error

**Solution**: Check logs
```bash
modal app logs news-gtts-api
```

### Issue: Cold start too slow

**Solutions**:
1. Keep endpoints warm:
```python
@app.function(
    keep_warm=1  # Keep 1 instance warm
)
```

2. Use lighter models for faster startup

### Issue: Out of memory

**Solutions**:
1. Increase memory:
```python
@app.function(
    memory=8192  # 8GB RAM
)
```

2. Use smaller models or batch sizes

### Issue: GPU not available

**Solution**: Check Modal plan supports GPU
```bash
modal profile current
```

## Cost Optimization Tips

### 1. Use CPU for Simple Tasks

```python
@app.function(
    gpu=None,  # No GPU
    # Use for translation, sentiment analysis
)
```

### 2. Model Caching

Models are cached automatically in volumes, reducing load time.

### 3. Batch Requests

Process multiple texts in one call:
```python
{
    "texts": ["text1", "text2", "text3"]
}
```

### 4. Monitor Usage

Set budget alerts in Modal dashboard to avoid surprises.

## Production Checklist

- [ ] Modal account created and authenticated
- [ ] App deployed successfully
- [ ] Endpoint URLs saved
- [ ] Streamlit app configured with Modal URLs
- [ ] Health endpoint tested
- [ ] Complete analysis tested with sample company
- [ ] Audio generation verified
- [ ] Error handling tested
- [ ] Logs monitored
- [ ] Budget alerts set
- [ ] Documentation updated with your URLs

## Next Steps

1. **Custom Domain** (Optional)
   - Point your domain to Modal endpoints
   - Configure in Modal dashboard

2. **CI/CD Integration**
   - Add `modal deploy` to your GitHub Actions
   - Auto-deploy on push

3. **Monitoring**
   - Set up alerts for errors
   - Track response times
   - Monitor costs

4. **Scaling**
   - Configure auto-scaling limits
   - Set max concurrent instances
   - Optimize for your traffic patterns

## Support

- **Modal Docs**: https://modal.com/docs
- **Modal Discord**: https://discord.gg/modal
- **GitHub Issues**: Report bugs in your repo

---

## Quick Reference

### Common Commands

```bash
# Deploy
modal deploy modal_deploy.py

# View logs
modal app logs news-gtts-api

# Test locally
modal run modal_deploy.py

# Stop app
modal app stop news-gtts-api

# Delete app
modal app delete news-gtts-api

# Check token
modal token current
```

### Endpoint Template

```python
@app.function(
    image=image,
    gpu="T4",           # GPU type
    timeout=600,        # Timeout in seconds
    memory=4096,        # RAM in MB
    cpu=2,              # Number of CPUs
    keep_warm=0,        # Keep instances warm
    retries=2           # Auto-retry on failure
)
@modal.web_endpoint(method="POST")
def my_function(data: Dict) -> Dict:
    # Your code here
    return {"result": "success"}
```

---

**You're all set! Your News-GTTS API is now running on Modal's serverless infrastructure! 🚀**
