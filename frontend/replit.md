# Reelstack - Video Library Application

## Overview
Reelstack is a personal video library application that allows users to save and organize video content from various platforms (YouTube, Instagram, TikTok, etc.) without the distractions of endless scrolling, ads, or social pressure.

**Current State**: Fully functional frontend application running on Vite + TypeScript

## Recent Changes
- **2024-11-09**: Enhanced search and customization features
  - **Added local backend thumbnail support** - Frontend now properly displays thumbnails stored on backend (/tmp/) by prepending API_URL
  - **Added "Clear Search" button (🧹)** - Resets search and reloads all videos from backend with one click
  - **Enhanced AI Search button** - Auto-clears search input when clicked to prevent filtering AI results
  - **Added "Customize" field** - Users can ask AI to customize tags when saving videos
  - **Added "Summary Customisation" section** - Dashboard section where users can set their AI summarization preferences
  - Enhanced search UI with three buttons: instant filter, AI Search (🤖), and Clear (🧹)
  - All customization preferences saved to localStorage for persistence
  - Thumbnail logic now handles both local backend thumbnails and external URLs (YouTube, TikTok, etc.)

- **2024-11-08 (Late Evening)**: Major UX improvements
  - **Moved video input form from dashboard to home page** - Users can now add videos directly from the landing page
  - Added beautiful frosted glass "Start Building Your Library" section below hero on home page
  - Removed "Add New Video" section from dashboard for cleaner collection view
  - Removed placeholder "Your saved reels will appear here" div from home page
  - Dashboard now focuses purely on video collection management (search, sort, view)
  
- **2024-11-08 (Evening)**: Enhanced Instagram Reels support
  - Fixed username extraction to skip reserved path segments ("reel", "p", "reels", "tv", "stories", "explore")
  - Removed broken Instagram oEmbed API call (required access token)
  - Improved fallback metadata: post ID extraction, themed thumbnails, better descriptions
  - Enhanced Gemini AI prompts with Instagram-specific content category inference
  - AI now generates highly relevant tags for Reels (lifestyle, entertainment, educational, creative categories)

- **2024-11-08 (Earlier)**: Enhanced YouTube Shorts support
  - Implemented YouTube oEmbed API for better Shorts metadata extraction
  - Added YouTube video ID extraction for high-quality thumbnails (maxresdefault.jpg)
  - Enhanced Gemini AI prompts for more precise tag generation
  - Improved platform-specific fallback metadata
  - Updated TypeScript config to include vite/client types
  
- **2024-11-08**: Imported from GitHub and configured for Replit environment
  - Changed server port from 3000 to 5000 for Replit compatibility
  - Added `allowedHosts: ['all']` to vite.config.ts to allow Replit proxy access
  - Configured HMR (Hot Module Reload) for proper proxying (WSS on port 443)
  - Added .env.local file for GEMINI_API_KEY configuration
  - Updated .gitignore to exclude environment files
  - Set up development workflow and deployment configuration

## Project Architecture

### Tech Stack
- **Frontend Framework**: Vite + TypeScript (vanilla, no React/Vue/Angular)
- **Styling**: TailwindCSS (via CDN)
- **AI Integration**: Google Gemini API (@google/genai)
- **Storage**: LocalStorage for video data persistence
- **Metadata**: 
  - YouTube oEmbed API for YouTube videos (including Shorts)
  - noembed.com API for other platforms
  - Custom video ID extraction for thumbnail generation

### File Structure
```
/
├── index.html          # Main HTML with embedded styles and structure
├── index.tsx           # TypeScript entry point with all app logic
├── vite.config.ts      # Vite configuration (port 5000, HMR setup)
├── package.json        # Dependencies and scripts
├── tsconfig.json       # TypeScript configuration
├── .env.local          # Environment variables (GEMINI_API_KEY)
└── README.md           # Original project documentation
```

### Key Features
1. **Landing Page**: Marketing site with manifesto and feature highlights
2. **Dashboard**: Video collection management interface
3. **Video Saving**: One-click saving from any platform via URL
4. **Smart Search**: AI-powered video organization (using Gemini API)
5. **Custom Cursor**: Interactive cursor effects for enhanced UX
6. **Scroll Animations**: Reveal animations on scroll

### Configuration
- **Server**: Runs on port 5000 (0.0.0.0)
- **HMR**: Configured for Replit proxy (WSS on port 443)
- **Environment**: VITE_GEMINI_API_KEY required in .env.local or as environment variable

### API Integration
The app uses Google's Gemini API for AI-powered tag generation. Users need to:
1. Get a Gemini API key from Google AI Studio (https://ai.google.dev/)
2. Add it as a secret with key name `VITE_GEMINI_API_KEY`
3. Or add it to .env.local as `VITE_GEMINI_API_KEY=your_key_here`

If no API key is provided, the app will use fallback tags based on the platform (YouTube, Instagram, TikTok).

### Development
- **Start Dev Server**: `npm run dev`
- **Build**: `npm run build`
- **Preview**: `npm run preview`

## User Preferences
None documented yet.
