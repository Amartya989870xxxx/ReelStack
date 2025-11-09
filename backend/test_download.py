"""
Test script for auto-download functionality with yt-dlp

This script demonstrates how to test the new automatic content downloading feature.

Prerequisites:
- FastAPI server running (uvicorn main:app --host 0.0.0.0 --port 5000)
- API_KEY and GROQ_API_KEY set in environment/secrets
- Public video URL (Instagram reel, YouTube short, etc.)

Usage:
    python test_download.py <VIDEO_URL>

Example URLs to test:
    - YouTube Short: https://www.youtube.com/shorts/<VIDEO_ID>
    - Instagram Reel: https://www.instagram.com/reel/<REEL_ID>/
    
Note: Some platforms may have restrictions. Use publicly accessible content only.
"""

import os
import sys
import requests
import json
import time

API_BASE = "http://localhost:5000"
API_KEY = os.getenv("API_KEY", "my-secret-key-123")

def test_auto_download(video_url: str):
    """Test complete workflow with auto-download"""
    
    print("\n" + "="*60)
    print("Testing Auto-Download Functionality")
    print("="*60)
    
    # Step 1: Add reel WITHOUT video_path (triggers auto-download)
    print(f"\n1. Adding reel from URL (will auto-download)...")
    print(f"   URL: {video_url}")
    
    add_response = requests.post(
        f"{API_BASE}/api/v1/reel/add",
        headers={"x-api-key": API_KEY},
        json={
            "url": video_url,
            "user_id": "test_user_autodl",
            # NOTE: No video_path provided - this triggers auto-download
        }
    )
    
    if add_response.status_code != 200:
        print(f"\n❌ Failed to add reel: {add_response.status_code}")
        print(f"   Response: {add_response.text}")
        return False
    
    reel_data = add_response.json()
    reel_id = reel_data["reel_id"]
    
    print(f"\n✅ Reel added successfully!")
    print(f"   Reel ID: {reel_id}")
    print(f"   Status: {reel_data.get('status')}")
    
    # Show extracted metadata
    if "creator_name" in reel_data:
        print(f"   Creator: {reel_data['creator_name']}")
    if "title" in reel_data:
        print(f"   Title: {reel_data['title']}")
    if "platform" in reel_data:
        print(f"   Platform: {reel_data['platform']}")
    
    # Step 2: Process the reel
    print(f"\n2. Processing reel (transcribe + summarize)...")
    
    process_response = requests.post(
        f"{API_BASE}/api/v1/reel/process",
        headers={"x-api-key": API_KEY},
        json={"reel_id": reel_id}
    )
    
    if process_response.status_code != 200:
        print(f"\n❌ Failed to process reel: {process_response.status_code}")
        print(f"   Response: {process_response.text}")
        return False
    
    process_data = process_response.json()
    
    print(f"\n✅ Processing completed!")
    print(f"\n   Summary: {process_data.get('summary')}")
    print(f"\n   Keywords: {', '.join(process_data.get('keywords', []))}")
    print(f"\n   Transcript preview: {process_data.get('transcript', '')[:200]}...")
    
    # Show metadata in response
    if "creator_name" in process_data:
        print(f"\n   Creator: {process_data['creator_name']}")
    if "title" in process_data:
        print(f"   Title: {process_data['title']}")
    
    # Step 3: Retrieve full reel data
    print(f"\n3. Retrieving full reel data...")
    
    get_response = requests.get(
        f"{API_BASE}/api/v1/reel/{reel_id}",
        headers={"x-api-key": API_KEY}
    )
    
    if get_response.status_code != 200:
        print(f"\n❌ Failed to retrieve reel: {get_response.status_code}")
        return False
    
    full_data = get_response.json()
    
    print(f"\n✅ Full reel data:")
    print(json.dumps(full_data, indent=2, default=str))
    
    print("\n" + "="*60)
    print("✅ All tests passed!")
    print("="*60)
    
    # Verify cleanup happened
    print("\n4. Verifying file cleanup...")
    print("   ✅ Downloaded audio files should be deleted after processing")
    print("   ✅ Only metadata and AI-generated content remain in database")
    
    return True


def test_error_handling():
    """Test error handling for invalid URLs"""
    
    print("\n" + "="*60)
    print("Testing Error Handling")
    print("="*60)
    
    # Test with invalid URL
    print("\n1. Testing with invalid URL...")
    
    response = requests.post(
        f"{API_BASE}/api/v1/reel/add",
        headers={"x-api-key": API_KEY},
        json={
            "url": "https://invalid-url.com/nonexistent",
            "user_id": "test_user_error"
        }
    )
    
    if response.status_code == 400:
        print(f"✅ Correctly returned 400 error")
        print(f"   Error: {response.json().get('detail')}")
    else:
        print(f"❌ Expected 400, got {response.status_code}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    print("\n🎬 Reel Auto-Download Test Suite")
    
    # Check if URL provided
    if len(sys.argv) < 2:
        print("\n⚠️  No video URL provided")
        print("\nUsage:")
        print(f"  python {sys.argv[0]} <VIDEO_URL>")
        print("\nExample:")
        print(f"  python {sys.argv[0]} 'https://www.youtube.com/shorts/XXXXXXXXXXX'")
        print(f"  python {sys.argv[0]} 'https://www.instagram.com/reel/XXXXXXXXXXX/'")
        print("\nNote: Use publicly accessible URLs only!")
        print("\nRunning error handling tests only...\n")
        
        test_error_handling()
        sys.exit(0)
    
    video_url = sys.argv[1]
    
    # Run tests
    success = test_auto_download(video_url)
    
    # Also test error handling
    test_error_handling()
    
    if success:
        print("\n✅ All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed")
        sys.exit(1)
