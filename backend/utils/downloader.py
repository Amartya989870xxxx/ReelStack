import yt_dlp
import os
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class ContentDownloader:
    """Download video content and extract metadata using yt-dlp"""
    
    def __init__(self, output_dir: str = "/tmp/reels"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def download_and_extract(self, url: str) -> Tuple[str, Dict]:
        """
        Download audio from URL and extract metadata
        
        Args:
            url: URL of the content (Instagram, YouTube, TikTok, etc.)
        
        Returns:
            Tuple of (audio_file_path, metadata_dict)
        
        Raises:
            Exception: If download fails
        """
        try:
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_template = os.path.join(self.output_dir, f"reel_{timestamp}.%(ext)s")
            
            # Configure yt-dlp options
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': output_template,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            # Download and extract info
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info(f"Downloading content from: {url}")
                info = ydl.extract_info(url, download=True)
                
                if not info:
                    raise Exception("Failed to extract video information")
                
                # Get the audio file path
                audio_path = os.path.join(self.output_dir, f"reel_{timestamp}.mp3")
                
                # Extract metadata
                metadata = self._extract_metadata(info)
                
                logger.info(f"Successfully downloaded and extracted metadata for: {metadata.get('title', 'Unknown')}")
                
                return audio_path, metadata
        
        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            if "Private video" in error_msg or "Video unavailable" in error_msg:
                raise Exception(f"Unable to access video: {error_msg}. The content may be private, deleted, or restricted.")
            elif "login" in error_msg.lower():
                raise Exception("This content requires authentication. Please provide a publicly accessible URL.")
            else:
                raise Exception(f"Download failed: {error_msg}")
        except Exception as e:
            logger.error(f"Error downloading content from {url}: {str(e)}")
            raise Exception(f"Failed to download content: {str(e)}")
    
    def _extract_metadata(self, info: Dict) -> Dict:
        """Extract relevant metadata from yt-dlp info dict"""
        
        # Determine platform
        platform = self._detect_platform(info)
        
        # Extract metadata with fallbacks
        metadata = {
            'creator_name': info.get('uploader') or info.get('channel') or info.get('creator') or 'Unknown',
            'title': info.get('title') or info.get('fulltitle') or 'Untitled',
            'thumbnail_url': info.get('thumbnail') or None,
            'upload_date': self._format_upload_date(info.get('upload_date')),
            'platform': platform,
            'view_count': info.get('view_count') or 0,
        }
        
        return metadata
    
    def _detect_platform(self, info: Dict) -> str:
        """Detect the platform from URL or extractor info"""
        extractor = info.get('extractor', '').lower()
        webpage_url = info.get('webpage_url', '').lower()
        
        if 'instagram' in extractor or 'instagram.com' in webpage_url:
            return 'instagram'
        elif 'youtube' in extractor or 'youtube.com' in webpage_url or 'youtu.be' in webpage_url:
            return 'youtube'
        elif 'tiktok' in extractor or 'tiktok.com' in webpage_url:
            return 'tiktok'
        elif 'twitter' in extractor or 'x.com' in webpage_url or 'twitter.com' in webpage_url:
            return 'twitter'
        else:
            return info.get('extractor_key', 'unknown')
    
    def _format_upload_date(self, upload_date: Optional[str]) -> Optional[str]:
        """Convert yt-dlp date format (YYYYMMDD) to readable format"""
        if not upload_date:
            return None
        
        try:
            # yt-dlp returns dates as YYYYMMDD strings
            if len(upload_date) == 8:
                year = upload_date[:4]
                month = upload_date[4:6]
                day = upload_date[6:8]
                return f"{year}-{month}-{day}"
            return upload_date
        except Exception:
            return upload_date
    
    def cleanup(self, file_path: str) -> bool:
        """Delete downloaded audio file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error cleaning up file {file_path}: {str(e)}")
            return False


# Example usage and testing
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    downloader = ContentDownloader()
    
    # Test with a public YouTube short
    test_url = "https://www.youtube.com/shorts/dQw4w9WgXcQ"
    
    try:
        audio_path, metadata = downloader.download_and_extract(test_url)
        print(f"\n✅ Download successful!")
        print(f"Audio file: {audio_path}")
        print(f"Metadata: {metadata}")
        
        # Cleanup
        downloader.cleanup(audio_path)
        print("\n✅ Cleanup successful!")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
