#!/usr/bin/env python3
"""
Test script for GET /api/v1/reels endpoint
"""

import os
import requests

# Get API configuration
API_KEY = os.getenv('API_KEY', 'my-secret-key-123')
REPLIT_DOMAIN = os.getenv('REPLIT_DEV_DOMAIN') or os.getenv('REPLIT_DOMAINS')
BASE_URL = f"https://{REPLIT_DOMAIN}" if REPLIT_DOMAIN else "http://localhost:5000"

def test_get_reels():
    """Test GET /api/v1/reels endpoint"""
    
    print("="*70)
    print("Testing GET /api/v1/reels Endpoint")
    print("="*70)
    print(f"\nBase URL: {BASE_URL}")
    print(f"API Key: {API_KEY}\n")
    
    # Test 1: Get reels for user123
    print("Test 1: Get reels for user123")
    print("-" * 70)
    
    response = requests.get(
        f"{BASE_URL}/api/v1/reels",
        params={"user_id": "user123"},
        headers={"x-api-key": API_KEY},
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}\n")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success! Found {len(data['reels'])} reels")
        if data['reels']:
            print(f"\nFirst reel:")
            first_reel = data['reels'][0]
            print(f"  Reel ID: {first_reel.get('reel_id')}")
            print(f"  User ID: {first_reel.get('user_id')}")
            print(f"  URL: {first_reel.get('url')}")
            print(f"  Status: {first_reel.get('status')}")
            print(f"  Created: {first_reel.get('created_at')}")
    else:
        print(f"❌ Failed with status {response.status_code}")
    
    # Test 2: Invalid API key
    print("\n" + "="*70)
    print("Test 2: Invalid API Key (should fail)")
    print("-" * 70)
    
    response = requests.get(
        f"{BASE_URL}/api/v1/reels",
        params={"user_id": "user123"},
        headers={"x-api-key": "invalid-key"},
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 401:
        print("✅ Correctly rejected invalid API key")
    else:
        print(f"❌ Expected 401, got {response.status_code}")
    
    # Test 3: Missing user_id
    print("\n" + "="*70)
    print("Test 3: Missing user_id parameter (should fail)")
    print("-" * 70)
    
    response = requests.get(
        f"{BASE_URL}/api/v1/reels",
        headers={"x-api-key": API_KEY},
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 422:
        print("✅ Correctly rejected missing user_id")
    else:
        print(f"⚠️  Expected 422, got {response.status_code}")
    
    # Test 4: User with no reels
    print("\n" + "="*70)
    print("Test 4: User with no reels")
    print("-" * 70)
    
    response = requests.get(
        f"{BASE_URL}/api/v1/reels",
        params={"user_id": "nonexistent-user-999"},
        headers={"x-api-key": API_KEY},
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        data = response.json()
        if len(data['reels']) == 0:
            print("✅ Correctly returned empty list for user with no reels")
        else:
            print(f"⚠️  Unexpected reels found: {len(data['reels'])}")
    
    print("\n" + "="*70)
    print("Testing Complete!")
    print("="*70)

if __name__ == '__main__':
    try:
        test_get_reels()
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
