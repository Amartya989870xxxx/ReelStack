import requests
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://0.0.0.0:5000"
API_KEY = os.getenv("API_KEY")

headers = {
    "x-api-key": API_KEY,
    "Content-Type": "application/json"
}

def create_sample_video():
    """Create a simple video file with audio for testing"""
    from moviepy import ColorClip, AudioClip
    import numpy as np
    
    duration = 3
    
    def make_frame(t):
        freq = 440
        return np.sin(2 * np.pi * freq * t)
    
    audio = AudioClip(make_frame, duration=duration, fps=44100)
    
    video = ColorClip(size=(640, 480), color=(255, 0, 0), duration=duration)
    video = video.with_audio(audio)
    
    video_path = "/tmp/test_reel.mp4"
    video.write_videofile(video_path, fps=24, codec='libx264', audio_codec='aac', logger=None)
    video.close()
    
    print(f"Created test video at: {video_path}")
    return video_path

def test_full_flow():
    print("\n=== Creating Sample Video ===")
    video_path = create_sample_video()
    
    print("\n=== Adding Reel ===")
    data = {
        "url": "https://example.com/test-reel",
        "user_id": "test-user",
        "video_path": video_path
    }
    response = requests.post(f"{BASE_URL}/api/v1/reel/add", headers=headers, json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code != 200:
        print("Failed to add reel")
        return
    
    reel_id = response.json()["reel_id"]
    
    print(f"\n=== Processing Reel {reel_id} ===")
    process_data = {"reel_id": reel_id}
    response = requests.post(f"{BASE_URL}/api/v1/reel/process", headers=headers, json=process_data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Summary: {result.get('summary')}")
        print(f"Keywords: {result.get('keywords')}")
        print(f"Transcript: {result.get('transcript')[:200]}..." if result.get('transcript') else "No transcript")
    else:
        print(f"Error: {response.json()}")
    
    print(f"\n=== Retrieving Full Reel Data ===")
    response = requests.get(f"{BASE_URL}/api/v1/reel/{reel_id}", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Full data: {response.json()}")

if __name__ == "__main__":
    test_full_flow()
