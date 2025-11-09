"""
Reel Processing API Test Suite

This script tests all API endpoints using Python requests.

=== PowerShell Testing Commands ===

For Windows users, use these PowerShell commands to test the API:

1. Add Reel:
Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/add" `
  -Method POST `
  -Headers @{"x-api-key"="your-api-key-here"} `
  -ContentType "application/json" `
  -Body '{"url":"https://instagram.com/reel/test","user_id":"test_user","video_path":"C:/path/to/video.mp4"}'

2. Process Reel (replace REEL_ID with actual UUID from step 1):
Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/process" `
  -Method POST `
  -Headers @{"x-api-key"="your-api-key-here"} `
  -ContentType "application/json" `
  -Body '{"reel_id":"REEL_ID"}'

3. Get Reel Results (replace REEL_ID):
Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/REEL_ID" `
  -Method GET `
  -Headers @{"x-api-key"="your-api-key-here"}

=== Bash/Linux Testing Commands ===

For Linux/Mac users, use curl:

1. Add Reel:
curl -X POST "http://localhost:5000/api/v1/reel/add" \
  -H "x-api-key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://instagram.com/reel/test","user_id":"test_user","video_path":"/path/to/video.mp4"}'

2. Process Reel:
curl -X POST "http://localhost:5000/api/v1/reel/process" \
  -H "x-api-key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{"reel_id":"REEL_ID"}'

3. Get Reel:
curl -X GET "http://localhost:5000/api/v1/reel/REEL_ID" \
  -H "x-api-key: your-api-key-here"

"""

import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://0.0.0.0:5000"
API_KEY = os.getenv("API_KEY")

headers = {"x-api-key": API_KEY, "Content-Type": "application/json"}


def test_root():
    print("\n=== Testing Root Endpoint ===")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_add_reel():
    print("\n=== Testing POST /api/v1/reel/add ===")
    data = {
        "url": "https://example.com/reel1",
        "user_id": "user123",
        "video_path": "test_video_2.mp4"
    }
    response = requests.post(f"{BASE_URL}/api/v1/reel/add",
                             headers=headers,
                             json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 200:
        return response.json()["reel_id"]
    return None


def test_get_reel(reel_id):
    print(f"\n=== Testing GET /api/v1/reel/{reel_id} ===")
    response = requests.get(f"{BASE_URL}/api/v1/reel/{reel_id}",
                            headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_auth_failure():
    print("\n=== Testing Authentication Failure ===")
    bad_headers = {"x-api-key": "wrong-key"}
    response = requests.get(f"{BASE_URL}/api/v1/reel/test-id",
                            headers=bad_headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 401


if __name__ == "__main__":
    print("Starting API Tests...")

    test_root()

    reel_id = test_add_reel()

    if reel_id:
        test_get_reel(reel_id)

    test_auth_failure()

    print("\n=== Tests Complete ===")
