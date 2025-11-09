# Reel Processing API

## Overview
FastAPI backend application for processing video reels with automatic content downloading, AI-powered transcription, and summarization using Groq's Whisper and Llama models. Supports Instagram, YouTube, TikTok, and other platforms via yt-dlp.

## Recent Changes (November 9, 2025)

### Latest Update: AI-Powered Keyword Search
- Added POST /api/v1/search/ai endpoint for intelligent reel search
- Uses Groq/Llama 3.1 8B Instant to extract semantic keywords from queries
- Workflow: AI extracts keywords → matches against title/summary/keywords → ranks by relevance
- Supports both phrase and word-level matching for better results
- Optional user_id parameter (searches all reels if omitted)
- Returns both matched reels and extracted query_keywords
- Handles edge cases (no reels, missing content, API failures with fallback)

### Previous: Production-Ready Startup Scripts
- Created comprehensive startup scripts (start_backend.sh, start_backend.py)
- Added automatic environment verification and database initialization
- Configured workflow for public URL exposure on port 5000
- Added status checker (check_status.py) for diagnostics
- Fixed webview configuration for global accessibility
- Updated documentation with quick start guide

### Previous: Auto-Download Feature
- Added yt-dlp integration for automatic content downloading
- Implemented metadata extraction (creator, title, thumbnail, upload date, platform, view count)
- Updated database schema with 6 new metadata columns
- Enhanced summarization prompts with creator and title context
- Added smart cleanup for temporary files (preserves user data)
- Created ContentDownloader utility in utils/downloader.py
- Updated all endpoints to support and return metadata
- Added test_download.py for testing auto-download functionality

### Initial Implementation
- Created complete FastAPI backend with three main endpoints
- Integrated PostgreSQL database for reel storage
- Implemented modular AI service architecture
- Implemented Groq provider (Whisper + Llama 3.1)
- Added example provider templates (Grok, Gemini, OpenAI)
- Added API key authentication for all endpoints
- Set up moviepy and ffmpeg for audio extraction
- Created database initialization script and test suite
- Created comprehensive AI service documentation

## Project Architecture

### Tech Stack
- **Framework**: FastAPI
- **Database**: PostgreSQL (Replit-managed)
- **AI Services**: Groq API (Whisper Large V3 Turbo, Llama 3.1 8B)
- **Audio Processing**: MoviePy, FFmpeg
- **Authentication**: API Key via headers

### File Structure
```
.
├── main.py                     # FastAPI application with endpoints
├── ai_service.py              # Modular AI service architecture
├── providers_examples.py      # Example provider implementations (Grok, Gemini, OpenAI)
├── db_init.py                 # Database initialization script
├── start_backend.sh           # Quick startup script (shell)
├── start_backend.py           # Interactive startup script (Python)
├── check_status.py            # System status diagnostic tool
├── utils/
│   ├── __init__.py
│   ├── audio_extractor.py     # Audio extraction utility
│   ├── downloader.py          # Content downloader with yt-dlp
│   └── test_audio_extractor.py # Audio extractor tests
├── test_api.py                # API endpoint tests (with PowerShell/curl examples)
├── test_api.ps1              # PowerShell test script
├── test_process.py           # End-to-end processing tests
├── test_download.py          # Auto-download feature tests
├── requirements.txt          # Python dependencies
├── pyproject.toml            # Poetry dependencies
├── .env.example              # Environment variables template
├── .gitignore               # Git ignore patterns
├── README.md                 # API documentation
├── AI_SERVICE_GUIDE.md       # Guide for adding AI providers
├── TESTING.md               # Complete testing guide
└── replit.md                 # This file
```

### Database Schema
Table: `reels`
- `reel_id` (UUID, primary key)
- `url` (TEXT)
- `user_id` (TEXT)
- `video_path` (TEXT, optional)
- `created_at` (TIMESTAMP)
- `status` (TEXT: 'added', 'processed')
- `transcript` (TEXT)
- `summary` (TEXT)
- `keywords` (TEXT[])
- `creator_name` (TEXT) - extracted from URL
- `title` (TEXT) - extracted from URL
- `thumbnail_url` (TEXT) - extracted from URL
- `upload_date` (TEXT) - extracted from URL
- `platform` (TEXT) - detected platform (instagram/youtube/tiktok)
- `view_count` (INTEGER) - extracted from URL

### API Endpoints

1. **POST /api/v1/reel/add**
   - Adds new reel to database
   - Requires: url, user_id, optional video_path
   - Returns: reel_id, status, metadata

2. **POST /api/v1/reel/process**
   - Processes video: extracts audio → transcribes → summarizes
   - Requires: reel_id
   - Returns: summary, keywords, transcript, metadata

3. **GET /api/v1/reel/{reel_id}**
   - Retrieves full reel data by ID
   - Returns: all reel fields

4. **GET /api/v1/reels**
   - Retrieves all reels for a user
   - Requires: user_id (query parameter)
   - Returns: array of reels ordered by created_at DESC

5. **POST /api/v1/search/ai**
   - AI-powered keyword-based search through reels
   - Requires: query (required), user_id (optional query parameters)
   - Uses Groq/Llama 3.1 8B to extract semantic keywords from query
   - Matches keywords against title, summary, keywords, creator
   - Returns: matched reels sorted by relevance + extracted query_keywords
   - Supports phrase and word-level matching for better accuracy

### Environment Variables
- `DATABASE_URL`: PostgreSQL connection (auto-configured)
- `GROQ_API_KEY`: Groq API authentication
- `API_KEY`: API authentication key

### Workflow & Startup
- **FastAPI Server**: Configured to run start_backend.sh on port 5000
- **Automatic Checks**: Environment validation, database initialization, public URL display
- **Manual Start**: Run `./start_backend.sh` or `python start_backend.py`
- **Status Check**: Run `python check_status.py` for diagnostics
- **Public Access**: Automatically exposed via Replit webview on port 5000

## Dependencies
- fastapi: Web framework
- uvicorn: ASGI server
- groq: Groq API client
- moviepy: Video/audio processing
- psycopg2-binary: PostgreSQL adapter
- python-dotenv: Environment variables
- requests: HTTP client (for testing)
- pydantic: Data validation
- yt-dlp: Video downloading and metadata extraction
- ffmpeg: Audio extraction (system package)

## Testing
- Run `python test_api.py` to test all endpoints
- Run `python test_process.py` for end-to-end processing tests
- Run `python test_download.py <VIDEO_URL>` to test auto-download with real URLs
- Run `.\test_api.ps1` for PowerShell testing (Windows)
- See `TESTING.md` for complete testing guide with PowerShell and curl commands

## Security
- All endpoints require `x-api-key` header
- API keys stored in Replit Secrets
- No secrets exposed in code or logs
