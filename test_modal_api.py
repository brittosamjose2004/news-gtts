#!/usr/bin/env python3
"""
Test script for Modal deployment
"""

import requests
import json
import sys
from pathlib import Path

def load_config():
    """Load configuration"""
    config_path = Path("config.json")
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    else:
        print("❌ config.json not found!")
        sys.exit(1)

def test_health_endpoint(base_url):
    """Test health check endpoint"""
    print("\n🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed!")
            print(f"   Version: {data.get('version')}")
            print(f"   Languages: {', '.join(data.get('supported_languages', []))}")
            print(f"   Models: {', '.join(data.get('supported_models', []))}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_complete_analysis(api_url, company="Tesla"):
    """Test complete analysis endpoint"""
    print(f"\n🔍 Testing complete analysis for {company}...")
    
    payload = {
        "company_name": company,
        "output_language": "en",
        "voice": "neutral",
        "speed": 1.0,
        "quality": "high"
    }
    
    try:
        print("   Sending request...")
        response = requests.post(api_url, json=payload, timeout=180)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("success"):
                print(f"✅ Analysis completed successfully!")
                print(f"   Company: {data.get('company_name')}")
                print(f"   Sentiment: {data.get('sentiment')}")
                print(f"   Score: {data.get('sentiment_score', 0):.2f}")
                print(f"   Articles found: {len(data.get('news_articles', []))}")
                print(f"   Audio available: {'audio_base64' in data}")
                print(f"   Model used: {data.get('model_used', 'N/A')}")
                return True
            else:
                print(f"❌ Analysis failed: {data.get('error')}")
                print(f"   Details: {data.get('details', 'No details')}")
                return False
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("📋 MODAL DEPLOYMENT TEST SCRIPT")
    print("=" * 60)
    
    # Load configuration
    config = load_config()
    api_mode = config.get("api_mode", "local")
    
    print(f"\n📌 Current API Mode: {api_mode.upper()}")
    
    deployment = config["deployment"][api_mode]
    base_url = deployment.get("base_url")
    
    print(f"📡 Base URL: {base_url}")
    
    # Test based on mode
    if api_mode == "modal":
        endpoints = deployment.get("endpoints", {})
        
        # Test health endpoint
        health_url = endpoints.get("health", base_url)
        health_ok = test_health_endpoint(health_url)
        
        # Test complete analysis
        analysis_url = endpoints.get("complete_analysis")
        if analysis_url:
            analysis_ok = test_complete_analysis(analysis_url)
        else:
            print("\n⚠️  Complete analysis endpoint not configured")
            analysis_ok = False
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Health Check: {'✅ PASS' if health_ok else '❌ FAIL'}")
        print(f"Complete Analysis: {'✅ PASS' if analysis_ok else '❌ FAIL'}")
        
        if health_ok and analysis_ok:
            print("\n🎉 All tests passed! Modal deployment is working correctly.")
            sys.exit(0)
        else:
            print("\n⚠️  Some tests failed. Check your Modal deployment.")
            sys.exit(1)
    
    else:  # local mode
        # Test local endpoints
        health_url = f"{base_url}/api/health"
        analysis_url = f"{base_url}/api/complete_analysis"
        
        health_ok = test_health_endpoint(health_url)
        analysis_ok = test_complete_analysis(analysis_url)
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Health Check: {'✅ PASS' if health_ok else '❌ FAIL'}")
        print(f"Complete Analysis: {'✅ PASS' if analysis_ok else '❌ FAIL'}")
        
        if health_ok and analysis_ok:
            print("\n🎉 All tests passed! Local API is working correctly.")
            sys.exit(0)
        else:
            print("\n⚠️  Some tests failed. Check your local API server.")
            print("   Make sure to run: python api.py")
            sys.exit(1)

if __name__ == "__main__":
    main()
