# API Testing Guide

This guide shows how to test the Reel Processing API using different tools.

## Quick Start

### Python (Recommended)
```bash
python test_api.py
```

### PowerShell (Windows)
```powershell
.\test_api.ps1
```

## Manual Testing

### Environment Setup

First, set your API key:

**PowerShell:**
```powershell
$env:API_KEY = "your-api-key-here"
```

**Bash:**
```bash
export API_KEY="your-api-key-here"
```

---

## PowerShell Commands

### 1. Add a Reel

```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/add" `
  -Method POST `
  -Headers @{"x-api-key"="your-api-key-here"} `
  -ContentType "application/json" `
  -Body '{"url":"https://instagram.com/reel/test","user_id":"test_user","video_path":"C:/path/to/video.mp4"}'
```

**Response:**
```json
{
  "reel_id": "uuid-here",
  "status": "added"
}
```

### 2. Process a Reel

Replace `REEL_ID` with the UUID from step 1:

```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/process" `
  -Method POST `
  -Headers @{"x-api-key"="your-api-key-here"} `
  -ContentType "application/json" `
  -Body '{"reel_id":"REEL_ID"}'
```

**Response:**
```json
{
  "summary": "2-3 sentence summary...",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "transcript": "Full transcript text..."
}
```

### 3. Get Reel Data

```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/REEL_ID" `
  -Method GET `
  -Headers @{"x-api-key"="your-api-key-here"}
```

**Response:**
```json
{
  "reel_id": "uuid-here",
  "url": "https://instagram.com/reel/test",
  "user_id": "test_user",
  "video_path": "C:/path/to/video.mp4",
  "created_at": "2025-11-08T12:00:00",
  "status": "processed",
  "transcript": "Full transcript...",
  "summary": "Summary text...",
  "keywords": ["keyword1", "keyword2"]
}
```

### PowerShell - Pretty Print JSON

To format the response nicely:

```powershell
$response = Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/REEL_ID" `
  -Method GET `
  -Headers @{"x-api-key"="your-api-key-here"}

$response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

---

## Curl Commands (Linux/Mac/Git Bash)

### 1. Add a Reel

```bash
curl -X POST "http://localhost:5000/api/v1/reel/add" \
  -H "x-api-key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://instagram.com/reel/test","user_id":"test_user","video_path":"/path/to/video.mp4"}'
```

### 2. Process a Reel

```bash
curl -X POST "http://localhost:5000/api/v1/reel/process" \
  -H "x-api-key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{"reel_id":"REEL_ID"}'
```

### 3. Get Reel Data

```bash
curl -X GET "http://localhost:5000/api/v1/reel/REEL_ID" \
  -H "x-api-key: your-api-key-here"
```

### Curl - Pretty Print JSON

```bash
curl -X GET "http://localhost:5000/api/v1/reel/REEL_ID" \
  -H "x-api-key: your-api-key-here" | jq
```

---

## Python Requests

```python
import requests
import os

API_KEY = os.getenv("API_KEY")
BASE_URL = "http://localhost:5000"
headers = {"x-api-key": API_KEY, "Content-Type": "application/json"}

# Add reel
response = requests.post(
    f"{BASE_URL}/api/v1/reel/add",
    headers=headers,
    json={
        "url": "https://instagram.com/reel/test",
        "user_id": "test_user",
        "video_path": "/path/to/video.mp4"
    }
)
reel_id = response.json()["reel_id"]
print(f"Reel ID: {reel_id}")

# Process reel
response = requests.post(
    f"{BASE_URL}/api/v1/reel/process",
    headers=headers,
    json={"reel_id": reel_id}
)
result = response.json()
print(f"Summary: {result['summary']}")
print(f"Keywords: {result['keywords']}")

# Get reel
response = requests.get(f"{BASE_URL}/api/v1/reel/{reel_id}", headers=headers)
print(response.json())
```

---

## Testing with Real Video

To test the full processing pipeline:

1. **Prepare a video file** with audio
2. **Update the video_path** in your request to point to the actual file
3. **Add the reel**
4. **Process the reel** (this will extract audio, transcribe, and summarize)

**Example with actual file:**

```powershell
# PowerShell
$videoPath = "C:\Users\YourName\Videos\sample.mp4"
$addBody = @{
    url = "https://instagram.com/reel/sample"
    user_id = "test_user"
    video_path = $videoPath
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:5000/api/v1/reel/add" `
  -Method POST `
  -Headers @{"x-api-key"=$env:API_KEY} `
  -ContentType "application/json" `
  -Body $addBody
```

---

## Common Issues

### 401 Unauthorized
- Check that `x-api-key` header is set correctly
- Verify your API key is configured in environment variables

### 404 Not Found
- Ensure the server is running on port 5000
- Check that you're using the correct reel_id

### 500 Processing Error
- Verify the video file exists at the specified path
- Ensure the video has an audio track
- Check server logs for detailed error messages

### Connection Refused
- Make sure the FastAPI server is running
- Check that port 5000 is not blocked by firewall

---

## Automated Testing

Run the full test suite:

```bash
# Python tests
python test_api.py
python test_process.py

# PowerShell tests
.\test_api.ps1
```

## Documentation

- [README.md](README.md) - API documentation
- [AI_SERVICE_GUIDE.md](AI_SERVICE_GUIDE.md) - Guide for adding AI providers
