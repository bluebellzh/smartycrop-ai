#!/usr/bin/env python3
"""
Test Hugging Face API Token
"""
import os
import requests

def test_huggingface_token():
    """Test if Hugging Face API token is working"""
    token = os.environ.get('HUGGINGFACE_API_TOKEN')
    
    if not token:
        print("❌ HUGGINGFACE_API_TOKEN not found in environment variables")
        print("💡 Set it with: export HUGGINGFACE_API_TOKEN='your_token_here'")
        return False
    
    print(f"🔑 Testing token: {token[:10]}...")
    
    # Test token with a simple API call
    headers = {"Authorization": f"Bearer {token}"}
    url = "https://api-inference.huggingface.co/models/bert-base-uncased"
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            print("✅ Token is valid and working!")
            print("🎉 You can now use real AI virtual try-on models")
            return True
        elif response.status_code == 401:
            print("❌ Token is invalid or expired")
            print("💡 Please check your token and try again")
            return False
        else:
            print(f"⚠️ Unexpected response: {response.status_code}")
            print("💡 Token might be valid but API might be busy")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        print("💡 Check your internet connection")
        return False

if __name__ == "__main__":
    print("🧪 Testing Hugging Face API Token...")
    test_huggingface_token()