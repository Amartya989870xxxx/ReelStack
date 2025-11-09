import os
import tempfile
import logging
from typing import Optional
from moviepy import VideoFileClip

logger = logging.getLogger(__name__)


class AudioExtractionError(Exception):
    pass


def extract_audio_from_video(
    video_path: str,
    output_path: Optional[str] = None
) -> str:
    """
    Extract audio from a video file.
    
    Args:
        video_path: Path to the input video file
        output_path: Optional path for the output audio file.
                    If not provided, creates a temporary .mp3 file
    
    Returns:
        Path to the extracted audio file
    
    Raises:
        AudioExtractionError: If extraction fails or video has no audio
        FileNotFoundError: If video file doesn't exist
    
    Example:
        >>> audio_path = extract_audio_from_video("/path/to/video.mp4")
        >>> print(audio_path)
        /tmp/tmpxyz123.mp3
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    if output_path is None:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            output_path = tmp.name
    
    video = None
    try:
        logger.info(f"Loading video from: {video_path}")
        video = VideoFileClip(video_path)
        
        if video.audio is None:
            raise AudioExtractionError(f"Video has no audio track: {video_path}")
        
        logger.info(f"Extracting audio to: {output_path}")
        video.audio.write_audiofile(output_path, logger=None)
        
        logger.info(f"Audio extraction successful: {output_path}")
        return output_path
        
    except Exception as e:
        if os.path.exists(output_path):
            os.remove(output_path)
        
        if isinstance(e, AudioExtractionError):
            raise
        
        logger.error(f"Failed to extract audio: {str(e)}")
        raise AudioExtractionError(f"Audio extraction failed: {str(e)}") from e
        
    finally:
        if video is not None:
            video.close()
