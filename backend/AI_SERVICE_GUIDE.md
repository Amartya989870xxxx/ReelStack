# AI Service Architecture Guide

## Overview

The AI service is designed with a modular architecture that makes it easy to add new AI providers without changing the main application code.

## Architecture

```
AIService (main interface)
    └── AIProvider (abstract base class)
        ├── GroqProvider (current implementation)
        ├── GrokProvider (example for future)
        ├── GeminiProvider (example for future)
        └── OpenAIProvider (example for future)
```

## Current Implementation

### GroqProvider

The default provider using Groq's API:

```python
from ai_service import AIService

# Uses Groq by default (reads GROQ_API_KEY from environment)
ai_service = AIService()

# Transcribe audio
transcript = ai_service.transcribe_audio("/path/to/audio.mp3")

# Generate summary
result = ai_service.generate_summary(transcript)
summary = result["summary"]
keywords = result["keywords"]
```

## Adding a New Provider

### Step 1: Create Provider Class

Create a new class that inherits from `AIProvider`:

```python
from ai_service import AIProvider
from typing import Dict
import requests

class MyCustomProvider(AIProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.myprovider.com/v1"
    
    def transcribe_audio(self, audio_file_path: str) -> str:
        # Implement audio transcription
        with open(audio_file_path, "rb") as f:
            response = requests.post(
                f"{self.base_url}/transcribe",
                files={"audio": f},
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
        return response.json()["transcript"]
    
    def generate_summary(self, transcript: str) -> Dict[str, any]:
        # Implement text summarization
        response = requests.post(
            f"{self.base_url}/summarize",
            json={"text": transcript},
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()
```

### Step 2: Use Your Provider

```python
from ai_service import AIService
from my_provider import MyCustomProvider
import os

# Initialize your provider
my_provider = MyCustomProvider(api_key=os.getenv("MY_PROVIDER_API_KEY"))

# Use it with AIService
ai_service = AIService(provider=my_provider)

# Now all AI operations use your provider
transcript = ai_service.transcribe_audio("/path/to/audio.mp3")
result = ai_service.generate_summary(transcript)
```

### Step 3: Update main.py (Optional)

To use your provider in the main application:

```python
# In main.py
from my_provider import MyCustomProvider

# Replace the default initialization
ai_service = AIService(provider=MyCustomProvider(os.getenv("MY_PROVIDER_API_KEY")))
```

## Provider Interface

All providers must implement these methods:

### `transcribe_audio(audio_file_path: str) -> str`

**Input:**
- `audio_file_path`: Path to the audio file

**Output:**
- String containing the transcript

**Example:**
```python
transcript = provider.transcribe_audio("/tmp/audio.mp3")
# Returns: "This is the transcribed text..."
```

### `generate_summary(transcript: str) -> Dict[str, any]`

**Input:**
- `transcript`: The text to summarize

**Output:**
- Dictionary with keys:
  - `summary`: String (2-3 sentences)
  - `keywords`: List of strings (3-5 keywords)

**Example:**
```python
result = provider.generate_summary("Long transcript text here...")
# Returns: {
#     "summary": "This is a brief summary...",
#     "keywords": ["keyword1", "keyword2", "keyword3"]
# }
```

## Benefits of This Architecture

1. **Easy to Switch Providers**: Change providers without modifying application code
2. **Multiple Providers**: Use different providers for different endpoints
3. **Testing**: Mock providers for unit tests
4. **Fallback**: Implement fallback logic if one provider fails
5. **A/B Testing**: Compare results from different providers

## Example: Using Multiple Providers

```python
from ai_service import AIService
from ai_service import GroqProvider
from my_provider import MyCustomProvider

# Initialize multiple providers
groq = GroqProvider(api_key=os.getenv("GROQ_API_KEY"))
custom = MyCustomProvider(api_key=os.getenv("CUSTOM_API_KEY"))

# Use different providers for different operations
groq_service = AIService(provider=groq)
custom_service = AIService(provider=custom)

# Transcribe with Groq
transcript = groq_service.transcribe_audio("/path/to/audio.mp3")

# Summarize with custom provider
result = custom_service.generate_summary(transcript)
```

## Example Provider Templates

See `providers_examples.py` for ready-to-use templates for:
- Grok (xAI)
- Gemini (Google)
- OpenAI

## Testing Your Provider

Create a simple test:

```python
import os
from ai_service import AIService
from my_provider import MyCustomProvider

def test_provider():
    provider = MyCustomProvider(api_key=os.getenv("MY_PROVIDER_API_KEY"))
    ai_service = AIService(provider=provider)
    
    # Test transcription
    transcript = ai_service.transcribe_audio("/path/to/test/audio.mp3")
    print(f"Transcript: {transcript}")
    
    # Test summarization
    result = ai_service.generate_summary(transcript)
    print(f"Summary: {result['summary']}")
    print(f"Keywords: {result['keywords']}")

if __name__ == "__main__":
    test_provider()
```
