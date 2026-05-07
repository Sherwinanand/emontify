import cv2
import tempfile
import whisper
import streamlit as st

def extract_audio_from_video(video_path: str) -> str:
    """Extract audio from video file and save as temp wav file"""
    try:
        import moviepy.editor as mp
        
        video = mp.VideoFileClip(video_path)
        audio = video.audio
        
        temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        audio.write_audiofile(temp_audio.name, verbose=False, logger=None)
        
        video.close()
        audio.close()
        
        return temp_audio.name
    except ImportError:
        st.error("MoviePy not installed. Please install with: pip install moviepy")
        return None
    except Exception as e:
        st.error(f"Error extracting audio from video: {e}")
        return None

def transcribe_video(video_path: str) -> str:
    """Transcribe video by extracting audio first"""
    audio_path = extract_audio_from_video(video_path)
    if not audio_path:
        return ""
    
    try:
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        return result["text"].strip()
    except Exception as e:
        st.error(f"Error transcribing video: {e}")
        return ""
    finally:
        # Clean up temp file
        if audio_path and os.path.exists(audio_path):
            os.unlink(audio_path)