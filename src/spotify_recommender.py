import os
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import random
import streamlit as st

load_dotenv()

def get_spotify_client():
    client_id = os.getenv("SPOTIPY_CLIENT_ID")
    client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise ValueError("Set SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET in .env file")
    auth_manager = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
    return spotipy.Spotify(auth_manager=auth_manager)

# Enhanced emotion mapping with better genre variety
_EMOTION_MAP = {
    "joy": (["pop", "dance", "funk", "reggae"], 0.9, 0.8),
    "happy": (["pop", "dance", "funk", "reggae"], 0.9, 0.8),
    "sadness": (["acoustic", "folk", "blues", "indie"], 0.2, 0.3),
    "sad": (["acoustic", "folk", "blues", "indie"], 0.2, 0.3),
    "anger": (["metal", "punk", "hard-rock", "rock"], 0.2, 0.9),
    "fear": (["classical", "ambient", "electronic"], 0.15, 0.2),
    "surprise": (["indie", "rock", "alternative"], 0.6, 0.6),
    "neutral": (["indie", "chill", "lo-fi"], 0.5, 0.4),
    "disgust": (["rock", "alternative", "grunge"], 0.3, 0.6),
    "love": (["r-n-b", "soul", "pop"], 0.8, 0.6),
    "optimism": (["pop", "indie", "folk"], 0.7, 0.6),
    "pessimism": (["alternative", "indie", "rock"], 0.3, 0.4)
}

def map_emotion_to_spotify(emotion_label: str):
    key = emotion_label.lower()
    return _EMOTION_MAP.get(key, (["indie", "pop"], 0.5, 0.4))

def recommend_tracks(emotion_label: str, limit: int = 10):
    try:
        sp = get_spotify_client()
        seed_genres, target_valence, target_energy = map_emotion_to_spotify(emotion_label)
        
        tracks = []
        
        # Try recommendations API first (better quality)
        try:
            recommendations = sp.recommendations(
                seed_genres=seed_genres[:2],  # Spotify allows max 5 seeds total
                target_valence=target_valence,
                target_energy=target_energy,
                limit=limit
            )
            
            for track in recommendations['tracks']:
                tracks.append({
                    "name": track["name"],
                    "artists": ", ".join([a["name"] for a in track["artists"]]),
                    "spotify_url": track["external_urls"]["spotify"],
                    "preview_url": track.get("preview_url"),
                    "popularity": track.get("popularity", 0)
                })
        except Exception:
            # Fallback to search if recommendations fail
            for genre in seed_genres[:2]:
                offset = random.randint(0, 100)
                results = sp.search(q=f"genre:{genre}", type="track", limit=limit//2, offset=offset)
                
                for t in results["tracks"]["items"]:
                    tracks.append({
                        "name": t["name"],
                        "artists": ", ".join([a["name"] for a in t["artists"]]),
                        "spotify_url": t["external_urls"]["spotify"],
                        "preview_url": t.get("preview_url"),
                        "popularity": t.get("popularity", 0)
                    })
        
        # Sort by popularity and shuffle a bit
        tracks.sort(key=lambda x: x["popularity"], reverse=True)
        random.shuffle(tracks[:5])  # Shuffle top 5 to add variety
        
        return tracks[:limit]
    
    except Exception as e:
        st.error(f"Spotify API error: {e}")
        return []