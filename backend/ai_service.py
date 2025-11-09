import os
import json
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from groq import Groq

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    @abstractmethod
    def transcribe_audio(self, audio_file_path: str) -> str:
        pass
    
    @abstractmethod
    def generate_summary(self, transcript: str, creator_name: Optional[str] = None, title: Optional[str] = None) -> Dict[str, Any]:
        pass


class GroqProvider(AIProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.groq_base_url = "https://api.groq.com/openai/v1"
        self.client = Groq(api_key=api_key)
        self.whisper_model = "whisper-large-v3-turbo"
        self.text_model = "llama-3.1-8b-instant"
    
    def transcribe_audio(self, audio_file_path: str) -> str:
        logger.info(f"Transcribing audio with Groq Whisper: {audio_file_path}")
        
        with open(audio_file_path, "rb") as audio_file:
            transcription = self.client.audio.transcriptions.create(
                file=audio_file,
                model=self.whisper_model
            )
        
        transcript = transcription.text
        logger.info(f"Transcription completed: {transcript[:100]}...")
        return transcript
    
    def generate_summary(self, transcript: str, creator_name: Optional[str] = None, title: Optional[str] = None) -> Dict[str, Any]:
        logger.info("Generating summary with Groq Llama")
        
        system_prompt = "You are a helpful assistant that summarizes reel content."
        
        # Build context from metadata
        context = ""
        if creator_name and title:
            context = f"Summarize this reel by {creator_name} titled '{title}'. "
        elif creator_name:
            context = f"Summarize this reel by {creator_name}. "
        elif title:
            context = f"Summarize this reel titled '{title}'. "
        else:
            context = "Summarize this transcript. "
        
        user_prompt = (
            f"{context}"
            "Provide a 2-3 sentence summary and extract 3-5 keywords. "
            "Return only JSON: {\"summary\": \"...\", \"keywords\": [...]}\n\n"
            f"Transcript: {transcript}"
        )
        
        chat_completion = self.client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            model=self.text_model,
        )
        
        response_text = chat_completion.choices[0].message.content
        logger.info(f"LLM response: {response_text}")
        
        try:
            if response_text:
                result = json.loads(response_text)
                return {
                    "summary": result.get("summary", ""),
                    "keywords": result.get("keywords", [])
                }
            else:
                return {"summary": "", "keywords": []}
        except json.JSONDecodeError:
            logger.warning("Failed to parse JSON from LLM, using raw response")
            return {"summary": response_text, "keywords": []}


class AIService:
    def __init__(self, provider: Optional[AIProvider] = None):
        if provider is None:
            groq_api_key = os.getenv("GROQ_API_KEY")
            if not groq_api_key:
                raise ValueError("GROQ_API_KEY environment variable must be set")
            provider = GroqProvider(groq_api_key)
        
        self.provider = provider
    
    def transcribe_audio(self, audio_file_path: str) -> str:
        return self.provider.transcribe_audio(audio_file_path)
    
    def generate_summary(self, transcript: str, creator_name: Optional[str] = None, title: Optional[str] = None) -> Dict[str, Any]:
        return self.provider.generate_summary(transcript, creator_name, title)
    
    def semantic_search_with_groq(self, query: str, reels: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Performs semantic search on reels using Groq/Llama model.
        
        Args:
            query: User's search query
            reels: List of reel dictionaries with title, summary, keywords, etc.
        
        Returns:
            List of top 10 relevant reels, ranked by semantic similarity
        """
        logger.info(f"Performing semantic search with query: {query}")
        
        if not reels:
            logger.info("No reels to search")
            return []
        
        # Filter out reels without any content to search
        searchable_reels = [
            reel for reel in reels 
            if reel.get('title') or reel.get('summary') or reel.get('keywords')
        ]
        
        if not searchable_reels:
            logger.info("No searchable reels (missing title/summary/keywords)")
            return []
        
        # Build context for the AI model
        reel_contexts = []
        for i, reel in enumerate(searchable_reels):
            title = reel.get('title') or 'Untitled'
            summary = reel.get('summary') or 'No summary'
            keywords = reel.get('keywords') or []
            creator = reel.get('creator_name') or 'Unknown'
            
            keywords_str = ', '.join(keywords) if isinstance(keywords, list) else str(keywords)
            
            context = f"""Reel {i}:
- ID: {reel.get('reel_id')}
- Title: {title}
- Creator: {creator}
- Summary: {summary}
- Keywords: {keywords_str}"""
            reel_contexts.append(context)
        
        all_reels_text = '\n\n'.join(reel_contexts)
        
        system_prompt = "You are a semantic search assistant that analyzes video reels and ranks them by relevance to user queries."
        
        user_prompt = f"""Given the user query: "{query}"

Analyze the following video reels and rank them by semantic relevance to the query. Consider the title, summary, keywords, and creator when determining relevance.

{all_reels_text}

CRITICAL: Return ONLY a valid JSON array of reel IDs. No explanations, no formatting, no additional text.
Maximum 10 reels, ordered from most to least relevant.

Example valid response: ["970b71e9-0f01-4568-8c9e-ef57d30b4ebc", "7d60948f-6614-4bab-8520-d1be66ae839c"]
If no reels match: []

Your response:"""
        
        try:
            # Use Groq client from provider
            if isinstance(self.provider, GroqProvider):
                chat_completion = self.provider.client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    model=self.provider.text_model,
                    temperature=0.3,
                )
                
                response_text = chat_completion.choices[0].message.content
                if response_text:
                    response_text = response_text.strip()
                else:
                    response_text = "[]"
                logger.info(f"Semantic search response: {response_text}")
                
                # Try to parse JSON response
                try:
                    ranked_ids = json.loads(response_text)
                except json.JSONDecodeError:
                    # Try to extract JSON array from verbose response
                    import re
                    json_match = re.search(r'\[[\s\S]*?\]', response_text)
                    if json_match:
                        try:
                            ranked_ids = json.loads(json_match.group(0))
                            logger.info(f"Extracted JSON from verbose response: {ranked_ids}")
                        except json.JSONDecodeError:
                            raise
                    else:
                        raise
                
                if not isinstance(ranked_ids, list):
                    logger.warning("AI response is not a list, returning all reels")
                    return searchable_reels[:10]
                
                # Limit to top 10
                ranked_ids = ranked_ids[:10]
                
                # Create a mapping of reel_id to reel object
                reel_map = {reel['reel_id']: reel for reel in searchable_reels}
                
                # Return reels in ranked order
                ranked_reels = []
                for reel_id in ranked_ids:
                    if reel_id in reel_map:
                        ranked_reels.append(reel_map[reel_id])
                
                logger.info(f"Returning {len(ranked_reels)} ranked reels")
                return ranked_reels
            else:
                logger.warning("Non-Groq provider detected, returning unranked results")
                return searchable_reels[:10]
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            return searchable_reels[:10]
        except Exception as e:
            logger.error(f"Error during semantic search: {e}")
            return searchable_reels[:10]
