import requests
from bs4 import BeautifulSoup
import urllib.parse
import random
import streamlit as st

# Import emotion mapping from spotify_recommender
from .spotify_recommender import map_emotion_to_spotify

def search_youtube_music(emotion_label: str, limit: int = 10):
    """
    Simple YouTube Music search using web scraping
    Note: For production, use YouTube Data API v3
    """
    try:
        seed_genres, _, _ = map_emotion_to_spotify(emotion_label)
        
        tracks = []
        search_terms = [
            f"{emotion_label} music",
            f"{emotion_label} songs",
            f"music for {emotion_label} mood"
        ]
        
        # Add genre-based searches
        for genre in seed_genres[:2]:
            search_terms.append(f"{genre} music")
            search_terms.append(f"best {genre} songs")
        
        for search_term in search_terms[:3]:  # Limit searches to avoid rate limiting
            try:
                encoded_query = urllib.parse.quote(search_term)
                url = f"https://www.youtube.com/results?search_query={encoded_query}"
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    # Simple approach: extract video info from page source
                    content = response.text
                    
                    # Look for video data in the page
                    import re
                    video_pattern = r'"videoId":"([^"]+)".*?"title":{"runs":\[{"text":"([^"]+)"}'
                    matches = re.findall(video_pattern, content)
                    
                    for video_id, title in matches[:limit//3]:
                        # Filter out obvious non-music content
                        if any(word in title.lower() for word in ['official', 'music', 'song', 'audio', 'lyrics']):
                            tracks.append({
                                "name": title.replace('\\"', '"'),
                                "artists": "Various Artists",
                                "youtube_url": f"https://www.youtube.com/watch?v={video_id}"
                            })
                
            except Exception as e:
                continue
        
        # Remove duplicates and shuffle
        seen_urls = set()
        unique_tracks = []
        for track in tracks:
            if track['youtube_url'] not in seen_urls:
                seen_urls.add(track['youtube_url'])
                unique_tracks.append(track)
        
        random.shuffle(unique_tracks)
        return unique_tracks[:limit]
    
    except Exception as e:
        st.error(f"YouTube search error: {e}")
        return []

# Fallback YouTube recommendations (predefined playlists)
FALLBACK_YOUTUBE_RECOMMENDATIONS = {
    "joy": [
        {"name": "Happy - Pharrell Williams", "artists": "Pharrell Williams", "youtube_url": "https://www.youtube.com/watch?v=ZbZSe6N_BXs"},
        {"name": "Can't Stop the Feeling - Justin Timberlake", "artists": "Justin Timberlake", "youtube_url": "https://www.youtube.com/watch?v=ru0K8uYEZWw"},
        {"name": "Good as Hell - Lizzo", "artists": "Lizzo", "youtube_url": "https://www.youtube.com/watch?v=SmbmeOgWsqE"},
    ],
    "sadness": [
        {"name": "Someone Like You - Adele", "artists": "Adele", "youtube_url": "https://www.youtube.com/watch?v=hLQl3WQQoQ0"},
        {"name": "Mad World - Gary Jules", "artists": "Gary Jules", "youtube_url": "https://www.youtube.com/watch?v=4N3N1MlvVc4"},
        {"name": "The Sound of Silence - Simon & Garfunkel", "artists": "Simon & Garfunkel", "youtube_url": "https://www.youtube.com/watch?v=4zLfCnGVeL4"},
    ],
    "anger": [
        {"name": "Break Stuff - Limp Bizkit", "artists": "Limp Bizkit", "youtube_url": "https://www.youtube.com/watch?v=ZpUYjpKg9KY"},
        {"name": "Killing in the Name - Rage Against the Machine", "artists": "Rage Against the Machine", "youtube_url": "https://www.youtube.com/watch?v=bWXazVhlyxQ"},
        {"name": "Bodies - Drowning Pool", "artists": "Drowning Pool", "youtube_url": "https://www.youtube.com/watch?v=04F4xlWSFh0"},
    ]
}

def get_fallback_youtube_recommendations(emotion_label: str, limit: int = 5):
    """Get fallback recommendations when web scraping fails"""
    emotion_key = emotion_label.lower()
    fallback_list = FALLBACK_YOUTUBE_RECOMMENDATIONS.get(emotion_key, FALLBACK_YOUTUBE_RECOMMENDATIONS["joy"])
    return fallback_list[:limit]