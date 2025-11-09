import os
import uuid
import json
import logging
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Header, status
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from ai_service import AIService
from utils import extract_audio_from_video
from utils.downloader import ContentDownloader

load_dotenv()

downloader = ContentDownloader()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Reel Processing API", version="1.0.0")

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Reel Processing API", version="1.0.0")

# Allow your frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",  # 👈 For hackathon/demo you can use '*', or replace with your frontend URL
        "https://your-frontend-name.replit.app",
        "http://localhost:5173"  # if testing locally
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_URL = os.getenv("DATABASE_URL")
API_KEY = os.getenv("API_KEY")

if not API_KEY:
    raise ValueError("API_KEY environment variable must be set")

ai_service = AIService()


def get_db_connection():
    return psycopg2.connect(DB_URL)


def verify_api_key(x_api_key: Optional[str] = Header(None)):
    if x_api_key != API_KEY:
        logger.warning(f"Invalid API key attempt: {x_api_key}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid API key")


class AddReelRequest(BaseModel):
    url: str
    user_id: str
    video_path: Optional[str] = None


class ProcessReelRequest(BaseModel):
    reel_id: str


@app.post("/api/v1/reel/add")
async def add_reel(request: AddReelRequest, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        reel_id = str(uuid.uuid4())

        # Initialize metadata fields
        creator_name = None
        title = None
        thumbnail_url = None
        upload_date = None
        platform = None
        view_count = None
        video_path = request.video_path

        # If no video_path provided, download content and extract metadata
        if not video_path:
            try:
                logger.info(
                    f"No video_path provided, downloading from URL: {request.url}"
                )
                audio_path, metadata = downloader.download_and_extract(
                    request.url)

                # Store metadata
                creator_name = metadata.get('creator_name')
                title = metadata.get('title')
                thumbnail_url = metadata.get('thumbnail_url')
                upload_date = metadata.get('upload_date')
                platform = metadata.get('platform')
                view_count = metadata.get('view_count')

                # Use audio_path as video_path for processing
                video_path = audio_path

                logger.info(
                    f"Successfully downloaded and extracted metadata: {title} by {creator_name}"
                )

            except Exception as e:
                cursor.close()
                conn.close()
                logger.error(
                    f"Failed to download content from {request.url}: {str(e)}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to download content: {str(e)}")

        # Insert reel with metadata
        cursor.execute(
            """
            INSERT INTO reels (
                reel_id, url, user_id, video_path, created_at, status,
                creator_name, title, thumbnail_url, upload_date, platform, view_count
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING reel_id, status, creator_name, title, platform
            """, (reel_id, request.url, request.user_id, video_path,
                  datetime.now(), "added", creator_name, title, thumbnail_url,
                  upload_date, platform, view_count))

        result = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()

        logger.info(f"Reel added successfully: {reel_id}")

        response = {"reel_id": result["reel_id"], "status": result["status"]}

        # Include metadata if available
        if result.get("creator_name"):
            response["creator_name"] = result["creator_name"]
        if result.get("title"):
            response["title"] = result["title"]
        if result.get("platform"):
            response["platform"] = result["platform"]

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding reel: {str(e)}")
        raise HTTPException(status_code=500,
                            detail=f"Database error: {str(e)}")


@app.post("/api/v1/reel/process")
async def process_reel(request: ProcessReelRequest,
                       x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT * FROM reels WHERE reel_id = %s",
                       (request.reel_id, ))
        reel = cursor.fetchone()

        if not reel:
            cursor.close()
            conn.close()
            raise HTTPException(status_code=404, detail="Reel not found")

        video_path = reel.get("video_path")

        if not video_path:
            cursor.close()
            conn.close()
            raise HTTPException(
                status_code=400,
                detail="No video_path available for processing")

        if not os.path.exists(video_path):
            cursor.close()
            conn.close()
            raise HTTPException(
                status_code=400,
                detail="Video file not found at specified path")

        logger.info(
            f"Processing reel {request.reel_id}: extracting audio from {video_path}"
        )

        # Get metadata for enhanced summarization
        creator_name = reel.get("creator_name")
        title = reel.get("title")
        thumbnail_url = reel.get("thumbnail_url")

        audio_path = None
        try:
            # Check if video_path is already an audio file (from yt-dlp download)
            if video_path.endswith('.mp3') or video_path.endswith('.m4a'):
                audio_path = video_path
                logger.info(f"Using downloaded audio file: {audio_path}")
            else:
                audio_path = extract_audio_from_video(video_path)

            transcript = ai_service.transcribe_audio(audio_path)

            # Include metadata in summarization
            result = ai_service.generate_summary(transcript, creator_name,
                                                 title)
            summary = result.get("summary", "")
            keywords = result.get("keywords", [])

            cursor.execute(
                """
                UPDATE reels 
                SET transcript = %s, summary = %s, keywords = %s, status = %s
                WHERE reel_id = %s
                """,
                (transcript, summary, keywords, "processed", request.reel_id))

            conn.commit()

            # Build response with metadata
            response = {
                "summary": summary,
                "keywords": keywords,
                "transcript": transcript
            }

            # Include metadata if available
            if creator_name:
                response["creator_name"] = creator_name
            if title:
                response["title"] = title
            if thumbnail_url:
                response["thumbnail_url"] = thumbnail_url

            return response

        finally:
            # Clean up audio file ONLY if it was extracted temporarily
            # Do NOT delete if audio_path == video_path (auto-downloaded file needed for reprocessing)
            if audio_path and os.path.exists(
                    audio_path) and audio_path != video_path:
                # Only delete temporary extracted audio files in /tmp
                if audio_path.startswith('/tmp/'):
                    os.remove(audio_path)
                    logger.info(
                        f"Cleaned up temporary extracted audio file: {audio_path}"
                    )
            # Note: Auto-downloaded files (where audio_path == video_path) are preserved for reprocessing

            cursor.close()
            conn.close()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing reel: {str(e)}")
        raise HTTPException(status_code=500,
                            detail=f"Processing error: {str(e)}")


@app.get("/api/v1/reel/{reel_id}")
async def get_reel(reel_id: str, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT * FROM reels WHERE reel_id = %s", (reel_id, ))
        reel = cursor.fetchone()

        cursor.close()
        conn.close()

        if not reel:
            raise HTTPException(status_code=404, detail="Reel not found")

        return dict(reel)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching reel: {str(e)}")
        raise HTTPException(status_code=500,
                            detail=f"Database error: {str(e)}")


@app.get("/api/v1/reels")
async def get_reels(user_id: str, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute(
            """
            SELECT reel_id, url, user_id, title, summary, keywords, 
                   thumbnail_url, platform, creator_name, created_at
            FROM reels 
            WHERE user_id = %s 
            ORDER BY created_at DESC
            """,
            (user_id, ))
        reels = cursor.fetchall()

        cursor.close()
        conn.close()

        return {"reels": [dict(reel) for reel in reels]}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching reels for user {user_id}: {str(e)}")
        raise HTTPException(status_code=500,
                            detail=f"Database error: {str(e)}")


@app.post("/api/v1/search/ai")
async def search_reels_with_ai(query: str, user_id: Optional[str] = None, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    try:
        # Step 1: Get reels from database
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        if user_id:
            cursor.execute(
                """
                SELECT reel_id, url, user_id, title, summary, keywords, 
                       thumbnail_url, platform, creator_name, created_at
                FROM reels 
                WHERE user_id = %s
                """,
                (user_id, ))
        else:
            cursor.execute(
                """
                SELECT reel_id, url, user_id, title, summary, keywords, 
                       thumbnail_url, platform, creator_name, created_at
                FROM reels
                """)
        
        reels = cursor.fetchall()
        cursor.close()
        conn.close()

        if not reels:
            return {"reels": [], "query_keywords": []}

        # Step 2: Use Groq to extract keywords from query
        logger.info(f"Extracting keywords from query: {query}")
        
        prompt = f"""You are an AI search assistant for a short video collection.
The user query is: "{query}"
Analyze the meaning of this query and output up to 5 most relevant keywords or short phrases
(comma-separated, lowercase).
Example: "I saw a video about a bot" → "ai bot, automation, chatbot, technology"

Your response (keywords only):"""

        try:
            from groq import Groq
            groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            
            chat_completion = groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama-3.1-8b-instant",
                temperature=0.3,
            )
            
            keywords_response = chat_completion.choices[0].message.content
            if keywords_response:
                keywords_response = keywords_response.strip()
            else:
                keywords_response = ""
            
            logger.info(f"Groq keywords response: {keywords_response}")
            
            # Parse keywords (split by comma)
            query_keywords = [kw.strip().lower() for kw in keywords_response.split(",") if kw.strip()]
            
        except Exception as e:
            logger.error(f"Error extracting keywords with Groq: {e}")
            query_keywords = query.lower().split()
        
        # Step 3: Filter and rank reels by keyword overlap
        scored_reels = []
        
        for reel in reels:
            reel_dict = dict(reel)
            
            # Combine reel text content
            title = (reel_dict.get('title') or '').lower()
            summary = (reel_dict.get('summary') or '').lower()
            keywords = reel_dict.get('keywords') or []
            
            # Convert keywords array to text
            if isinstance(keywords, list):
                keywords_text = ' '.join(keywords).lower()
            else:
                keywords_text = str(keywords).lower()
            
            combined_text = f"{title} {summary} {keywords_text}"
            
            # Count keyword matches (check both phrase and individual words)
            match_count = 0
            for keyword in query_keywords:
                # Check if the full keyword phrase exists
                if keyword in combined_text:
                    match_count += 1
                else:
                    # Also check individual words within the keyword phrase
                    keyword_words = keyword.split()
                    for word in keyword_words:
                        if len(word) > 2 and word in combined_text:
                            match_count += 0.5
            
            if match_count > 0:
                scored_reels.append((match_count, reel_dict))
        
        # Step 4: Sort by relevance (highest match count first)
        scored_reels.sort(key=lambda x: x[0], reverse=True)
        
        # Extract just the reel dictionaries
        ranked_reels = [reel for score, reel in scored_reels]
        
        logger.info(f"AI search for '{query}' returned {len(ranked_reels)} results (keywords: {query_keywords})")
        
        return {
            "reels": ranked_reels,
            "query_keywords": query_keywords
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error performing AI search: {str(e)}")
        raise HTTPException(status_code=500,
                            detail=f"Search error: {str(e)}")


@app.get("/")
async def root():
    return {"message": "Reel Processing API", "version": "1.0.0"}


@app.get("/api/v1/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

@app.delete("/api/v1/reel/{reel_id}")
async def delete_reel(reel_id: str, x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM reels WHERE reel_id = %s RETURNING reel_id;", (reel_id,))
        deleted = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()

        if not deleted:
            raise HTTPException(status_code=404, detail="Reel not found")

        logger.info(f"Deleted reel: {reel_id}")
        return {"status": "deleted", "reel_id": reel_id}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting reel: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
