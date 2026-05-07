from transformers import pipeline
from typing import Tuple, Dict
import logging

logging.getLogger("transformers").setLevel(logging.ERROR)

# Load models once (they download the first time)
_EMOTION_MODEL = "j-hartmann/emotion-english-distilroberta-base"
_SUMMARY_MODEL = "sshleifer/distilbart-cnn-12-6"

_emotion_pipe = None
_summary_pipe = None

def get_emotion_pipe():
    global _emotion_pipe
    if _emotion_pipe is None:
        _emotion_pipe = pipeline("text-classification", model=_EMOTION_MODEL, return_all_scores=True)
    return _emotion_pipe

def get_summary_pipe():
    global _summary_pipe
    if _summary_pipe is None:
        _summary_pipe = pipeline("summarization", model=_SUMMARY_MODEL)
    return _summary_pipe

def detect_emotion(text: str) -> Tuple[str, Dict[str, float]]:
    """
    Returns top_label, scores_dict
    """
    if not text.strip():
        return "neutral", {"neutral": 1.0}
    
    try:
        emotion_pipe = get_emotion_pipe()
        res = emotion_pipe(text, truncation=True)
        
        # res might be list-of-lists for batch inputs; normalize
        if isinstance(res, list) and len(res) and isinstance(res[0], list):
            scores = res[0]
        else:
            scores = res
        
        scores_dict = {d["label"].lower(): float(d["score"]) for d in scores}
        top_label = max(scores, key=lambda x: x["score"])["label"].lower()
        return top_label, scores_dict
    except Exception as e:
        st.error(f"Error in emotion detection: {e}")
        return "neutral", {"neutral": 1.0}

def summarize_text(text: str, max_length=80, min_length=20) -> str:
    """Summarize text using HF summarization pipeline."""
    if not text.strip():
        return ""
    
    if len(text.split()) < 20:
        return text.strip()
    
    try:
        summary_pipe = get_summary_pipe()
        summary = summary_pipe(text, max_length=max_length, min_length=min_length, do_sample=False)
        return summary[0]["summary_text"].strip()
    except Exception as e:
        return f"Summary unavailable: {str(e)}"