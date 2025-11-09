import os
import tempfile
import pytest
from moviepy import ColorClip, AudioClip
import numpy as np
from audio_extractor import extract_audio_from_video, AudioExtractionError


def create_test_video(path: str, duration: float = 2.0):
    """Create a simple test video with audio"""
    def make_frame(t):
        freq = 440
        return np.sin(2 * np.pi * freq * t)
    
    audio = AudioClip(make_frame, duration=duration, fps=44100)
    video = ColorClip(size=(320, 240), color=(255, 0, 0), duration=duration)
    video = video.with_audio(audio)
    video.write_videofile(path, fps=24, codec='libx264', audio_codec='aac', logger=None)
    video.close()


def create_silent_video(path: str, duration: float = 2.0):
    """Create a video without audio"""
    video = ColorClip(size=(320, 240), color=(0, 255, 0), duration=duration)
    video.write_videofile(path, fps=24, codec='libx264', logger=None)
    video.close()


def test_extract_audio_with_auto_path():
    """Test audio extraction with automatic output path"""
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        video_path = tmp.name
    
    try:
        create_test_video(video_path)
        
        audio_path = extract_audio_from_video(video_path)
        
        assert os.path.exists(audio_path)
        assert audio_path.endswith(".mp3")
        assert os.path.getsize(audio_path) > 0
        
        os.remove(audio_path)
        
    finally:
        if os.path.exists(video_path):
            os.remove(video_path)


def test_extract_audio_with_custom_path():
    """Test audio extraction with custom output path"""
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp_vid:
        video_path = tmp_vid.name
    
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_aud:
        audio_path = tmp_aud.name
    
    try:
        create_test_video(video_path)
        
        result_path = extract_audio_from_video(video_path, audio_path)
        
        assert result_path == audio_path
        assert os.path.exists(audio_path)
        assert os.path.getsize(audio_path) > 0
        
    finally:
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)


def test_video_file_not_found():
    """Test error handling for missing video file"""
    with pytest.raises(FileNotFoundError):
        extract_audio_from_video("/nonexistent/video.mp4")


def test_video_without_audio():
    """Test error handling for video without audio track"""
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        video_path = tmp.name
    
    try:
        create_silent_video(video_path)
        
        with pytest.raises(AudioExtractionError) as exc_info:
            extract_audio_from_video(video_path)
        
        assert "no audio track" in str(exc_info.value).lower()
        
    finally:
        if os.path.exists(video_path):
            os.remove(video_path)


if __name__ == "__main__":
    print("Running audio extractor tests...")
    
    print("\n1. Testing auto path generation...")
    test_extract_audio_with_auto_path()
    print("✓ Pass")
    
    print("\n2. Testing custom output path...")
    test_extract_audio_with_custom_path()
    print("✓ Pass")
    
    print("\n3. Testing missing file error...")
    try:
        test_video_file_not_found()
        print("✓ Pass")
    except AssertionError:
        print("✗ Fail")
    
    print("\n4. Testing video without audio...")
    try:
        test_video_without_audio()
        print("✓ Pass")
    except AssertionError:
        print("✗ Fail")
    
    print("\nAll tests completed!")
