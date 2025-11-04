"""
Simple test script for the backend API
"""
import requests
import base64
from pathlib import Path

# Backend URL
BASE_URL = "http://localhost:5000"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")

def test_caption_with_url():
    """Test caption generation with image URL"""
    print("🔍 Testing caption generation with URL...")
    
    # Sample image URL - smaller size
    image_url = "https://picsum.photos/800/600"
    
    # Download and encode the image
    try:
        img_response = requests.get(image_url, timeout=10)
        image_data = base64.b64encode(img_response.content).decode('utf-8')
    except Exception as e:
        print(f"❌ Failed to download image: {e}\n")
        return
    
    data = {
        "image": image_data,
        "tone": "casual",
        "add_hashtags": True,
        "add_emojis": True
    }
    
    print("Sending request to backend...")
    response = requests.post(f"{BASE_URL}/api/caption/instagram", json=data, timeout=60)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Caption: {result['caption']}")
        print(f"   Tone: {result['tone']}")
        print(f"   Metadata: {result['metadata']}\n")
    else:
        try:
            print(f"❌ Error: {response.text}\n")
        except:
            print(f"❌ Error: Status {response.status_code}\n")

def test_caption_with_file(image_path):
    """Test caption generation with local image file"""
    print(f"🔍 Testing caption generation with file: {image_path}...")
    
    if not Path(image_path).exists():
        print(f"❌ File not found: {image_path}\n")
        return
    
    # Read and encode image
    with open(image_path, 'rb') as f:
        image_data = base64.b64encode(f.read()).decode('utf-8')
    
    data = {
        "image": image_data,
        "tone": "witty",
        "add_hashtags": True,
        "add_emojis": True
    }
    
    response = requests.post(f"{BASE_URL}/api/caption/instagram", json=data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Caption: {result['caption']}")
        print(f"Hashtags: {', '.join(result['hashtags'])}")
        print(f"Tone: {result['tone']}\n")
    else:
        print(f"Error: {response.json()}\n")

def test_available_tones():
    """Test getting available tones"""
    print("🔍 Testing available tones endpoint...")
    response = requests.get(f"{BASE_URL}/api/caption/instagram/tones")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("Available tones:")
        for tone in result['tones']:
            example = result['examples'].get(tone, 'No example')
            print(f"  - {tone}: {example}")
        print()

if __name__ == "__main__":
    print("=" * 60)
    print("Backend API Testing")
    print("=" * 60 + "\n")
    
    # Test 1: Health check
    test_health()
    
    # Test 2: Available tones
    test_available_tones()
    
    # Test 3: Caption with URL
    test_caption_with_url()
    
    # Test 4: Caption with local file (uncomment and provide path)
    # test_caption_with_file("path/to/your/image.jpg")
    
    print("=" * 60)
    print("Testing complete!")
    print("=" * 60)
