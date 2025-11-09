# Reel Processing API

FastAPI backend for processing video reels with AI-powered transcription and summarization.

## Quick Start (Replit Environment)

### Option 1: Automatic Startup (Recommended)
Click the **Run** button in Replit - it will automatically:
- ✅ Check all environment variables
- ✅ Initialize the database
- ✅ Display your public URL and API key
- ✅ Start the FastAPI server

### Option 2: Manual Startup
```bash
# Quick start with all checks
./start_backend.sh

# Interactive startup with detailed info
python start_backend.py

# Check system status
python check_status.py
```

### Your API is Now Live!
After startup, you'll see:
- 🌐 **Public URL**: Your globally accessible API endpoint
- 🔑 **API Key**: Use this in the `x-api-key` header
- 📚 **Documentation**: Visit `/docs` for interactive API explorer

## Features

- **Auto-Download**: Automatically download content from Instagram, YouTube, TikTok, and other platforms
- **Metadata Extraction**: Extract creator name, title, thumbnail, upload date, platform, and view count
- **Add Reels**: Store reel metadata in PostgreSQL database
- **Process Reels**: Extract audio, transcribe with Groq Whisper, and summarize with Llama
- **Retrieve Reels**: Get full reel data including transcripts and summaries
- **API Authentication**: Secure endpoints with API key
- **Modular AI Service**: Easy to swap AI providers (Groq, OpenAI, Gemini, etc.)
- **Smart Cleanup**: Automatically cleans up temporary files while preserving user data

## Endpoints

### 1. POST /api/v1/reel/add
Add a new reel to the database with automatic content downloading.

**Mode 1: Auto-Download (Recommended)**
```json
{
  "url": "https://instagram.com/reel/example",
  "user_id": "user123"
  // Omit video_path to trigger auto-download
}
```

**Mode 2: Local File**
```json
{
  "url": "https://example.com/reel",
  "user_id": "user123",
  "video_path": "/path/to/video.mp4"
}
```

**Headers:**
- `x-api-key`: Your API key

**Response (with auto-download):**
```json
{
  "reel_id": "uuid-here",
  "status": "added",
  "creator_name": "username",
  "title": "Reel Title",
  "platform": "instagram"
}
```

**Supported Platforms:**
- Instagram (Reels)
- YouTube (Shorts & Videos)
- TikTok
- Twitter/X
- And many more via yt-dlp

### 2. POST /api/v1/reel/process
Process a reel: extract audio, transcribe, and generate summary.

**Request:**
```json
{
  "reel_id": "uuid-here"
}
```

**Headers:**
- `x-api-key`: Your API key

**Response:**
```json
{
  "summary": "2-3 sentence summary...",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "transcript": "Full transcript text...",
  "creator_name": "username",
  "title": "Reel Title",
  "thumbnail_url": "https://..."
}
```

Note: The summary is enhanced with metadata context when available (creator name and title).

### 3. GET /api/v1/reel/{reel_id}
Retrieve full reel data by reel ID.

**Headers:**
- `x-api-key`: Your API key

**Response:**
```json
{
  "reel_id": "uuid-here",
  "url": "https://example.com/reel",
  "user_id": "user123",
  "video_path": "/tmp/reels/...",
  "created_at": "2024-01-01T00:00:00",
  "status": "processed",
  "transcript": "Full transcript...",
  "summary": "Summary text...",
  "keywords": ["keyword1", "keyword2"],
  "creator_name": "username",
  "title": "Reel Title",
  "thumbnail_url": "https://...",
  "upload_date": "2024-01-01",
  "platform": "instagram",
  "view_count": 12345
}
```

### 4. GET /api/v1/reels
Retrieve all reels for a specific user.

**Query Parameters:**
- `user_id` (required): User identifier to filter reels

**Headers:**
- `x-api-key`: Your API key

**Response:**
```json
{
  "reels": [
    {
      "reel_id": "uuid-1",
      "url": "https://example.com/reel",
      "user_id": "user123",
      "video_path": "/tmp/reels/...",
      "created_at": "2024-01-02T00:00:00",
      "status": "processed",
      "transcript": "...",
      "summary": "...",
      "keywords": ["keyword1"],
      "creator_name": "username",
      "title": "Reel Title",
      "thumbnail_url": "https://...",
      "upload_date": "2024-01-01",
      "platform": "instagram",
      "view_count": 12345
    },
    {
      "reel_id": "uuid-2",
      "url": "https://example.com/another",
      "user_id": "user123",
      "created_at": "2024-01-01T00:00:00",
      "status": "added",
      ...
    }
  ]
}
```

**Note:** Results are ordered by `created_at` in descending order (newest first).

## Database Schema

```sql
CREATE TABLE reels (
    reel_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    url TEXT NOT NULL,
    user_id TEXT NOT NULL,
    video_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'added',
    transcript TEXT,
    summary TEXT,
    keywords TEXT[],
    -- Auto-downloaded metadata
    creator_name TEXT,
    title TEXT,
    thumbnail_url TEXT,
    upload_date TEXT,
    platform TEXT,
    view_count INTEGER
)
```

## Environment Variables

Required environment variables (see `.env.example`):

- `API_KEY`: Authentication key for API endpoints (required)
- `GROQ_API_KEY`: Groq API key for AI processing (required)
- `DATABASE_URL`: PostgreSQL connection string (auto-configured by Replit)

### Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Update the values in `.env` with your actual API keys

3. The API keys are automatically loaded from Replit Secrets in this environment

## Installation

### Prerequisites
- Python 3.10 or higher
- FFmpeg (for audio extraction)
- PostgreSQL database

### Setup

1. **Clone the repository or copy files**

2. **Install dependencies:**

   Using pip:
   ```bash
   pip install -r requirements.txt
   ```

   Or using Poetry (recommended):
   ```bash
   poetry install
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

4. **Initialize the database:**
   ```bash
   python db_init.py
   ```

5. **Run the server:**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 5000 --reload
   ```

6. **Access the API:**
   - API: http://localhost:5000
   - Docs: http://localhost:5000/docs

## Technologies Used

- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Database for persistent storage
- **Groq API** (default provider):
  - Whisper Large V3 Turbo for audio transcription
  - Llama 3.1 8B for text summarization
- **MoviePy**: Video/audio processing
- **FFmpeg**: Audio extraction
- **Modular AI Architecture**: Switch providers without changing application code

## Project Structure

```
.
├── main.py                  # FastAPI application with endpoints
├── ai_service.py           # Modular AI service architecture
├── providers_examples.py   # Example provider implementations
├── db_init.py             # Database initialization
├── utils/
│   ├── __init__.py
│   ├── audio_extractor.py      # Audio extraction utility
│   └── test_audio_extractor.py # Audio extractor tests
├── test_api.py            # API endpoint tests
├── test_process.py        # End-to-end processing tests
├── README.md              # API documentation (this file)
├── AI_SERVICE_GUIDE.md    # Guide for adding AI providers
└── replit.md              # Project memory and architecture
```

## AI Service Architecture

The application uses a modular AI service design that makes it easy to add new providers:

```python
from ai_service import AIService

# Default: Uses Groq
ai_service = AIService()

# Use a different provider
from providers_examples import GeminiProvider
ai_service = AIService(provider=GeminiProvider(api_key="..."))
```

See [AI_SERVICE_GUIDE.md](AI_SERVICE_GUIDE.md) for details on adding new AI providers.

## Testing

### Automated Tests

Run the Python test suite:
```bash
python test_api.py
python test_process.py
```

Run the PowerShell test suite (Windows):
```powershell
.\test_api.ps1
```

### Manual Testing

See [TESTING.md](TESTING.md) for complete testing guide with PowerShell and curl examples.

## Example Usage

```python
import requests

headers = {"x-api-key": "your-api-key"}

# Add a reel
response = requests.post(
    "http://your-domain/api/v1/reel/add",
    headers=headers,
    json={
        "url": "https://example.com/reel",
        "user_id": "user123",
        "video_path": "/path/to/video.mp4"
    }
)
reel_id = response.json()["reel_id"]

# Process the reel
response = requests.post(
    "http://your-domain/api/v1/reel/process",
    headers=headers,
    json={"reel_id": reel_id}
)
result = response.json()
print(f"Summary: {result['summary']}")
print(f"Keywords: {result['keywords']}")
```
