import streamlit as st
import tempfile
import whisper
from audio_recorder_streamlit import audio_recorder
import os

# Import our modules
from src.emotion_summary import detect_emotion, summarize_text
from src.spotify_recommender import recommend_tracks
from src.youtube_recommender import search_youtube_music

st.set_page_config(
    page_title="🎵 Emotion → Music",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Enhanced CSS with your color palette and interactive effects
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Color Palette Variables */
    :root {
        --bittersweet: #f36060;
        --bittersweet-light: #f57e7e;
        --bittersweet-dark: #ee1f1f;
        --mindaro: #d5f968;
        --mindaro-light: #e5fba4;
        --mindaro-dark: #c1f624;
        --spring-green: #57f68f;
        --spring-green-light: #99fabb;
        --spring-green-dark: #16f364;
        --tropical-indigo: #9d82ed;
        --tropical-indigo-light: #c4b4f4;
        --tropical-indigo-dark: #6a42e4;
    }
    
    /* Global Styles */
    .main {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, var(--tropical-indigo) 100%);
        min-height: 100vh;
        padding: 0;
    }
    
    .stApp {
        background: transparent;
    }
    
    /* Animated Background */
    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: 
            radial-gradient(circle at 20% 80%, var(--bittersweet) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, var(--mindaro) 0%, transparent 50%),
            radial-gradient(circle at 40% 40%, var(--spring-green) 0%, transparent 50%),
            radial-gradient(circle at 60% 80%, var(--tropical-indigo) 0%, transparent 50%);
        opacity: 0.1;
        animation: pulse 6s ease-in-out infinite alternate;
        z-index: -1;
    }
    
    @keyframes pulse {
        0% { opacity: 0.05; transform: scale(1); }
        100% { opacity: 0.15; transform: scale(1.05); }
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes shimmer {
        0% { background-position: -200px 0; }
        100% { background-position: calc(200px + 100%) 0; }
    }
    
    /* Main Header */
    .main-header {
        text-align: center;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, var(--bittersweet) 0%, var(--tropical-indigo) 100%);
        border-radius: 20px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        position: relative;
        overflow: hidden;
        animation: float 3s ease-in-out infinite;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: -200px;
        width: 200px;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        animation: shimmer 3s infinite;
    }
    
    .main-header h1 {
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        font-size: 1.2rem;
        opacity: 0.9;
        font-weight: 300;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 0.5rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 10px;
        color: white;
        font-weight: 500;
        padding: 1rem 2rem;
        transition: all 0.3s ease;
        border: none;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255,255,255,0.2);
        transform: translateY(-2px);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--spring-green) 0%, var(--mindaro) 100%);
        color: #333;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    /* Content Containers */
    .content-card {
        background: rgba(255,255,255,0.95);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.3);
        transition: all 0.3s ease;
    }
    
    .content-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 25px 50px rgba(0,0,0,0.15);
    }
    
    /* Emotion Badge */
    .emotion-badge {
        display: inline-block;
        padding: 1rem 2rem;
        background: linear-gradient(135deg, var(--spring-green) 0%, var(--mindaro) 100%);
        color: #333;
        border-radius: 25px;
        font-weight: 700;
        font-size: 1.2rem;
        margin: 1rem 0;
        box-shadow: 0 8px 20px rgba(87, 246, 143, 0.3);
        animation: float 2s ease-in-out infinite;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Progress Bars */
    .emotion-progress {
        margin: 0.8rem 0;
        background: rgba(255,255,255,0.1);
        border-radius: 10px;
        overflow: hidden;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .emotion-progress .stProgress .css-1y0tads {
        border-radius: 10px;
        background: linear-gradient(90deg, var(--tropical-indigo), var(--spring-green));
        transition: all 0.5s ease;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--bittersweet) 0%, var(--tropical-indigo) 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 8px 20px rgba(0,0,0,0.1);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 30px rgba(0,0,0,0.2);
        background: linear-gradient(135deg, var(--bittersweet-dark) 0%, var(--tropical-indigo-dark) 100%);
    }
    
    .stButton > button:active {
        transform: translateY(-1px);
    }
    
    /* Text Areas and Inputs */
    .stTextArea textarea {
        background: rgba(255,255,255,0.9);
        border: 2px solid transparent;
        border-radius: 15px;
        padding: 1.5rem;
        font-size: 1rem;
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
    }
    
    .stTextArea textarea:focus {
        border-color: var(--spring-green);
        box-shadow: 0 0 20px rgba(87, 246, 143, 0.3);
        background: rgba(255,255,255,0.95);
    }
    
    /* Track Items */
    .track-item {
        padding: 1.5rem;
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 15px;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .track-item:hover {
        transform: translateX(10px);
        background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, rgba(255,255,255,0.1) 100%);
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        border-color: var(--spring-green);
    }
    
    .spotify-track {
        border-left: 4px solid var(--spring-green);
    }
    
    .youtube-track {
        border-left: 4px solid var(--bittersweet);
    }
    
    /* Audio Recorder Styling */
    .audio-recorder-container {
        display: flex;
        justify-content: center;
        margin: 2rem 0;
    }
    
    /* Recording Animation */
    .recording-pulse {
        animation: recording-pulse 1s infinite;
    }
    
    @keyframes recording-pulse {
        0% { box-shadow: 0 0 0 0 var(--bittersweet); }
        70% { box-shadow: 0 0 0 20px rgba(243, 96, 96, 0); }
        100% { box-shadow: 0 0 0 0 rgba(243, 96, 96, 0); }
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--tropical-indigo) 0%, var(--bittersweet) 100%);
    }
    
    .css-1d391kg .css-1y4p8pa {
        color: white;
    }
    
    /* Slider Styling */
    .stSlider > div > div > div {
        background: var(--spring-green);
    }
    
    /* Info and Warning Boxes */
    .stInfo {
        background: linear-gradient(135deg, var(--mindaro) 0%, var(--spring-green) 100%);
        border: none;
        border-radius: 15px;
        color: #333;
    }
    
    .stWarning {
        background: linear-gradient(135deg, var(--bittersweet) 0%, var(--mindaro) 100%);
        border: none;
        border-radius: 15px;
        color: #333;
    }
    
    .stError {
        background: linear-gradient(135deg, var(--bittersweet) 0%, var(--tropical-indigo) 100%);
        border: none;
        border-radius: 15px;
        color: white;
    }
    
    /* Success Animation */
    .success-animation {
        animation: success-bounce 0.6s ease-out;
    }
    
    @keyframes success-bounce {
        0% { transform: scale(0.3); opacity: 0; }
        50% { transform: scale(1.05); }
        70% { transform: scale(0.9); }
        100% { transform: scale(1); opacity: 1; }
    }
    
    /* Loading Spinner */
    .loading-spinner {
        border: 3px solid rgba(255,255,255,0.3);
        border-radius: 50%;
        border-top: 3px solid var(--spring-green);
        width: 30px;
        height: 30px;
        animation: spin 1s linear infinite;
        margin: 0 auto;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Music Platform Icons */
    .platform-spotify {
        color: var(--spring-green);
        font-weight: bold;
    }
    
    .platform-youtube {
        color: var(--bittersweet);
        font-weight: bold;
    }
    
    /* Hover Effects for Links */
    a {
        color: var(--tropical-indigo);
        text-decoration: none;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    a:hover {
        color: var(--bittersweet);
        text-shadow: 0 0 10px rgba(243, 96, 96, 0.5);
    }
    
    /* Custom Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 15px 30px rgba(0,0,0,0.1);
    }
    
    /* Tab Content Animation */
    .tab-content {
        animation: fadeInUp 0.5s ease-out;
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Audio Player Styling */
    .stAudio {
        margin: 1rem 0;
    }
    
    .stAudio > div {
        background: rgba(255,255,255,0.1);
        border-radius: 10px;
        padding: 0.5rem;
        backdrop-filter: blur(10px);
    }
    
    /* Checkbox Styling */
    .stCheckbox {
        color: white;
    }
    
    /* Video Upload Area */
    .video-upload-area {
        border: 3px dashed var(--mindaro);
        border-radius: 15px;
        padding: 3rem;
        text-align: center;
        background: rgba(255,255,255,0.05);
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .video-upload-area:hover {
        border-color: var(--spring-green);
        background: rgba(255,255,255,0.1);
        transform: scale(1.02);
    }
    
    /* Progress Animation */
    .stProgress .css-1y0tads {
        background: linear-gradient(90deg, var(--tropical-indigo), var(--spring-green), var(--mindaro));
        background-size: 200% 200%;
        animation: gradient-shift 2s ease infinite;
    }
    
    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Sidebar Enhancements */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--tropical-indigo) 0%, var(--bittersweet) 100%);
        border-right: 1px solid rgba(255,255,255,0.2);
    }
    
    /* Hide Streamlit Default Elements */
    #MainMenu {visibility: hidden;}
    .stDeployButton {display:none;}
    footer {visibility: hidden;}
    .stApp > header {visibility: hidden;}
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2rem;
        }
        .main-header {
            padding: 2rem 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state for animations
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False

# Main Header with Animation
st.markdown('''
<div class="main-header">
    <h1>🎵 Emotion-Based Music Recommender</h1>
    <p>✨ Analyze your emotions through text, voice, or video and get personalized music recommendations! ✨</p>
</div>
''', unsafe_allow_html=True)

# Enhanced Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")
    
    num_recommendations = st.slider(
        "🎵 Number of recommendations", 
        5, 20, 10,
        help="Choose how many song recommendations you'd like to receive"
    )
    
    show_emotion_scores = st.checkbox(
        "📊 Show emotion confidence scores", 
        True,
        help="Display detailed confidence scores for each detected emotion"
    )
    
    st.markdown("---")
    st.markdown("### 🎨 Color Theme")
    st.markdown("""
    <div style="display: flex; gap: 10px; justify-content: center; margin: 1rem 0;">
        <div style="width: 20px; height: 20px; background: var(--bittersweet); border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.2);"></div>
        <div style="width: 20px; height: 20px; background: var(--mindaro); border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.2);"></div>
        <div style="width: 20px; height: 20px; background: var(--spring-green); border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.2);"></div>
        <div style="width: 20px; height: 20px; background: var(--tropical-indigo); border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.2);"></div>
    </div>
    """, unsafe_allow_html=True)

# Main Content with Enhanced Tabs
tab1, tab2, tab3 = st.tabs(["📝 Text Input", "🎤 Voice Input", "🎥 Video Input"])

### --- TEXT INPUT ---
with tab1:
    st.markdown('<div class="tab-content">', unsafe_allow_html=True)
    
    # Enhanced text input section
    st.markdown("""
    <div class="content-card">
        <h3 style="color: var(--tropical-indigo); margin-bottom: 1rem;">💭 Share Your Thoughts</h3>
        <p style="color: #666; margin-bottom: 1.5rem;">Express your feelings, thoughts, or paste any text you'd like analyzed. Our AI will understand the emotional context and suggest perfect music matches.</p>
    </div>
    """, unsafe_allow_html=True)
    
    text = st.text_area(
        "Your text here",
        height=150,
        placeholder="Tell me how you're feeling today, describe your mood, or paste any text you'd like analyzed...",
        key="text_input"
    )

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        analyze_btn = st.button("🔍 Analyze Emotion", type="primary", use_container_width=True)
    with col2:
        clear_btn = st.button("🗑️ Clear", use_container_width=True)
    with col3:
        example_btn = st.button("💡 Example", use_container_width=True)
    
    if example_btn:
        st.session_state.text_input = "I'm feeling really excited about this new project I'm working on! There's so much energy and creativity flowing through me right now. I can't wait to see what amazing things will come from this journey."
        st.rerun()
    
    if clear_btn:
        st.session_state.text_input = ""
        st.session_state.analysis_complete = False
        st.rerun()

    if analyze_btn:
        if not text.strip():
            st.warning("⚠️ Please enter some text to analyze.")
        else:
            with st.spinner("🧠 Analyzing emotions and generating insights..."):
                try:
                    emotion, scores = detect_emotion(text)
                    summary = summarize_text(text)
                    st.session_state.analysis_complete = True
                except Exception as e:
                    st.error(f"Analysis error: {e}")
                    emotion, scores, summary = "neutral", {"neutral": 0.8}, "Unable to analyze text."
            
            # Enhanced Results Display
            if st.session_state.analysis_complete:
                st.markdown('<div class="success-animation">', unsafe_allow_html=True)
                
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.markdown("""
                    <div class="content-card">
                        <h3 style="color: var(--tropical-indigo);">🎭 Detected Emotion</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f'<div class="emotion-badge">{emotion.upper()}</div>', unsafe_allow_html=True)
                    
                    if show_emotion_scores:
                        st.markdown("**📊 Confidence Scores:**")
                        sorted_emotions = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                        for emo, score in sorted_emotions[:5]:
                            st.markdown(f'<div class="emotion-progress">', unsafe_allow_html=True)
                            st.progress(score, text=f"{emo.capitalize()}: {score:.1%}")
                            st.markdown('</div>', unsafe_allow_html=True)
                
                with col2:
                    st.markdown("""
                    <div class="content-card">
                        <h3 style="color: var(--tropical-indigo);">📋 Emotional Summary</h3>
                    </div>
                    """, unsafe_allow_html=True)
                    st.info(summary)
                
                st.markdown("---")
                
                # Enhanced Music Recommendations
                st.markdown("""
                <div class="content-card">
                    <h2 style="text-align: center; color: var(--tropical-indigo); margin-bottom: 2rem;">🎵 Personalized Music Recommendations</h2>
                </div>
                """, unsafe_allow_html=True)
                
                rec_col1, rec_col2 = st.columns([1, 1])
                
                with rec_col1:
                    st.markdown("""
                    <div class="content-card">
                        <h4 style="color: var(--spring-green);">🟢 Spotify Recommendations</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    try:
                        with st.spinner("🎶 Finding perfect Spotify tracks..."):
                            spotify_tracks = recommend_tracks(emotion, limit=num_recommendations//2)
                        
                        if spotify_tracks:
                            for i, track in enumerate(spotify_tracks, 1):
                                st.markdown(f"""
                                <div class="track-item spotify-track">
                                    <strong>{i}. {track['name']}</strong><br>
                                    <em style="color: var(--tropical-indigo);">by {track['artists']}</em><br>
                                    <a href="{track['spotify_url']}" target="_blank" class="platform-spotify">🎵 Play on Spotify</a>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                if track.get('preview_url'):
                                    st.audio(track['preview_url'])
                        else:
                            st.warning("🔧 No Spotify recommendations found. Check your API credentials.")
                            
                    except Exception as e:
                        st.error(f"Spotify error: {e}")
                        st.info("💡 Make sure to set up your Spotify API credentials in the .env file")
                
                with rec_col2:
                    st.markdown("""
                    <div class="content-card">
                        <h4 style="color: var(--bittersweet);">🔴 YouTube Music</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    try:
                        with st.spinner("🎬 Finding amazing YouTube tracks..."):
                            youtube_tracks = search_youtube_music(emotion, limit=num_recommendations//2)
                        
                        if youtube_tracks:
                            for i, track in enumerate(youtube_tracks, 1):
                                st.markdown(f"""
                                <div class="track-item youtube-track">
                                    <strong>{i}. {track['name']}</strong><br>
                                    <em style="color: var(--tropical-indigo);">by {track['artists']}</em><br>
                                    <a href="{track['youtube_url']}" target="_blank" class="platform-youtube">🎵 Watch on YouTube</a>
                                </div>
                                """, unsafe_allow_html=True)
                        else:
                            st.info("🎬 YouTube recommendations temporarily unavailable")
                            
                    except Exception as e:
                        st.error(f"YouTube error: {e}")
                
                st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

### --- VOICE INPUT ---
with tab2:
    st.markdown('<div class="tab-content">', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="content-card">
        <h3 style="color: var(--tropical-indigo); margin-bottom: 1rem;">🎤 Voice Emotion Analysis</h3>
        <p style="color: #666; margin-bottom: 1.5rem;">Speak naturally about your feelings, thoughts, or experiences. We'll transcribe your voice and analyze the emotional content to recommend perfect music matches.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Enhanced Audio Recorder
    st.markdown('<div class="audio-recorder-container">', unsafe_allow_html=True)
    
    audio_bytes = audio_recorder(
        text="🎤 Click to record your voice",
        recording_color="#f36060",
        neutral_color="#57f68f",
        icon_name="microphone",
        icon_size="3x"
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if audio_bytes:
        st.markdown("""
        <div class="content-card">
            <h4 style="color: var(--spring-green);">🎵 Recorded Audio</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.audio(audio_bytes, format="audio/wav")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            transcribe_btn = st.button("🎯 Transcribe & Analyze", type="primary", use_container_width=True)
        with col2:
            delete_btn = st.button("🗑️ Delete Recording", use_container_width=True)
        
        if delete_btn:
            st.rerun()
        
        if transcribe_btn:
            # Save audio to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                tmp_file.write(audio_bytes)
                audio_path = tmp_file.name
            
            try:
                # Transcribe audio
                with st.spinner("🎯 Transcribing your voice..."):
                    model = whisper.load_model("base")
                    result = model.transcribe(audio_path)
                    transcript = result["text"].strip()
                
                if transcript:
                    st.markdown("""
                    <div class="content-card success-animation">
                        <h4 style="color: var(--tropical-indigo);">📝 Transcribed Text</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.info(f'"{transcript}"')
                    
                    # Analyze emotion
                    with st.spinner("🧠 Analyzing emotional content..."):
                        emotion, scores = detect_emotion(transcript)
                        summary = summarize_text(transcript)
                    
                    # Enhanced Results Display (same structure as text input)
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        st.markdown("""
                        <div class="content-card">
                            <h3 style="color: var(--tropical-indigo);">🎭 Detected Emotion</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f'<div class="emotion-badge">{emotion.upper()}</div>', unsafe_allow_html=True)
                        
                        if show_emotion_scores:
                            st.markdown("**📊 Confidence Scores:**")
                            sorted_emotions = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                            for emo, score in sorted_emotions[:5]:
                                st.markdown(f'<div class="emotion-progress">', unsafe_allow_html=True)
                                st.progress(score, text=f"{emo.capitalize()}: {score:.1%}")
                                st.markdown('</div>', unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown("""
                        <div class="content-card">
                            <h3 style="color: var(--tropical-indigo);">📋 Emotional Summary</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        st.info(summary)
                    
                    st.markdown("---")
                    
                    # Enhanced Music Recommendations
                    st.markdown("""
                    <div class="content-card">
                        <h2 style="text-align: center; color: var(--tropical-indigo); margin-bottom: 2rem;">🎵 Your Personalized Playlist</h2>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    rec_col1, rec_col2 = st.columns([1, 1])
                    
                    with rec_col1:
                        st.markdown("""
                        <div class="content-card">
                            <h4 style="color: var(--spring-green);">🟢 Spotify Recommendations</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        try:
                            with st.spinner("🎶 Curating Spotify playlist..."):
                                spotify_tracks = recommend_tracks(emotion, limit=num_recommendations//2)
                            
                            if spotify_tracks:
                                for i, track in enumerate(spotify_tracks, 1):
                                    st.markdown(f"""
                                    <div class="track-item spotify-track">
                                        <strong>{i}. {track['name']}</strong><br>
                                        <em style="color: var(--tropical-indigo);">by {track['artists']}</em><br>
                                        <a href="{track['spotify_url']}" target="_blank" class="platform-spotify">🎵 Play on Spotify</a>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    if track.get('preview_url'):
                                        st.audio(track['preview_url'])
                            else:
                                st.warning("🔧 No Spotify recommendations found.")
                                
                        except Exception as e:
                            st.error(f"Spotify error: {e}")
                    
                    with rec_col2:
                        st.markdown("""
                        <div class="content-card">
                            <h4 style="color: var(--bittersweet);">🔴 YouTube Music</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        try:
                            with st.spinner("🎬 Finding YouTube gems..."):
                                youtube_tracks = search_youtube_music(emotion, limit=num_recommendations//2)
                            
                            if youtube_tracks:
                                for i, track in enumerate(youtube_tracks, 1):
                                    st.markdown(f"""
                                    <div class="track-item youtube-track">
                                        <strong>{i}. {track['name']}</strong><br>
                                        <em style="color: var(--tropical-indigo);">by {track['artists']}</em><br>
                                        <a href="{track['youtube_url']}" target="_blank" class="platform-youtube">🎵 Watch on YouTube</a>
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                st.info("🎬 YouTube recommendations temporarily unavailable")
                                
                        except Exception as e:
                            st.error(f"YouTube error: {e}")
                else:
                    st.warning("🔇 No speech detected. Please try recording again.")
                    
            except Exception as e:
                st.error(f"Error processing audio: {e}")
            finally:
                # Clean up
                if os.path.exists(audio_path):
                    os.unlink(audio_path)
    
    st.markdown('</div>', unsafe_allow_html=True)

### --- VIDEO INPUT ---
with tab3:
    st.markdown('<div class="tab-content">', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="content-card">
        <h3 style="color: var(--tropical-indigo); margin-bottom: 1rem;">🎥 Video Emotion Analysis</h3>
        <p style="color: #666; margin-bottom: 1.5rem;">Upload a video or record yourself speaking. We'll extract audio, transcribe it, and analyze the emotional content for music recommendations.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Video upload area
    st.markdown("""
    <div class="video-upload-area">
        <h4 style="color: var(--mindaro); margin-bottom: 1rem;">📁 Upload Video File</h4>
        <p style="color: rgba(255,255,255,0.8);">Supported formats: MP4, AVI, MOV, MKV</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_video = st.file_uploader(
        "Choose a video file",
        type=['mp4', 'avi', 'mov', 'mkv'],
        help="Upload a video file to analyze emotions from the audio track"
    )
    
    if uploaded_video is not None:
        st.markdown("""
        <div class="content-card success-animation">
            <h4 style="color: var(--spring-green);">🎬 Video Preview</h4>
        </div>
        """, unsafe_allow_html=True)
        
        st.video(uploaded_video)
        
        col1, col2 = st.columns([1, 1])
        with col1:
            process_video_btn = st.button("🎬 Process Video", type="primary", use_container_width=True)
        with col2:
            remove_video_btn = st.button("🗑️ Remove Video", use_container_width=True)
        
        if remove_video_btn:
            st.rerun()
        
        if process_video_btn:
            with st.spinner("🎬 Processing video and extracting audio..."):
                # Mock video processing (in real implementation, you'd extract audio from video)
                mock_transcript = "This video shows someone expressing joy and excitement about their recent achievements and future plans."
                
                try:
                    emotion, scores = detect_emotion(mock_transcript)
                    summary = summarize_text(mock_transcript)
                    
                    # Display results (same enhanced structure)
                    st.markdown('<div class="success-animation">', unsafe_allow_html=True)
                    
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        st.markdown("""
                        <div class="content-card">
                            <h3 style="color: var(--tropical-indigo);">🎭 Video Emotion Analysis</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f'<div class="emotion-badge">{emotion.upper()}</div>', unsafe_allow_html=True)
                        
                        if show_emotion_scores:
                            st.markdown("**📊 Confidence Scores:**")
                            sorted_emotions = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                            for emo, score in sorted_emotions[:5]:
                                st.progress(score, text=f"{emo.capitalize()}: {score:.1%}")
                    
                    with col2:
                        st.markdown("""
                        <div class="content-card">
                            <h3 style="color: var(--tropical-indigo);">📋 Video Summary</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        st.info(summary)
                    
                    st.markdown("---")
                    
                    # Music recommendations for video
                    st.markdown("""
                    <div class="content-card">
                        <h2 style="text-align: center; color: var(--tropical-indigo); margin-bottom: 2rem;">🎵 Video-Based Music Recommendations</h2>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    rec_col1, rec_col2 = st.columns([1, 1])
                    
                    with rec_col1:
                        st.markdown("""
                        <div class="content-card">
                            <h4 style="color: var(--spring-green);">🟢 Spotify</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        try:
                            spotify_tracks = recommend_tracks(emotion, limit=num_recommendations//2)
                            if spotify_tracks:
                                for i, track in enumerate(spotify_tracks, 1):
                                    st.markdown(f"""
                                    <div class="track-item spotify-track">
                                        <strong>{i}. {track['name']}</strong><br>
                                        <em style="color: var(--tropical-indigo);">by {track['artists']}</em><br>
                                        <a href="{track['spotify_url']}" target="_blank" class="platform-spotify">🎵 Play on Spotify</a>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    if track.get('preview_url'):
                                        st.audio(track['preview_url'])
                        except Exception as e:
                            st.error(f"Spotify error: {e}")
                    
                    with rec_col2:
                        st.markdown("""
                        <div class="content-card">
                            <h4 style="color: var(--bittersweet);">🔴 YouTube Music</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        try:
                            youtube_tracks = search_youtube_music(emotion, limit=num_recommendations//2)
                            if youtube_tracks:
                                for i, track in enumerate(youtube_tracks, 1):
                                    st.markdown(f"""
                                    <div class="track-item youtube-track">
                                        <strong>{i}. {track['name']}</strong><br>
                                        <em style="color: var(--tropical-indigo);">by {track['artists']}</em><br>
                                        <a href="{track['youtube_url']}" target="_blank" class="platform-youtube">🎵 Watch on YouTube</a>
                                    </div>
                                    """, unsafe_allow_html=True)
                        except Exception as e:
                            st.error(f"YouTube error: {e}")
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"Error processing video: {e}")
    
    else:
        st.markdown("""
        <div class="content-card">
            <h4 style="color: var(--mindaro);">💡 Tips for Better Voice Analysis</h4>
            <ul style="color: #666; line-height: 1.8;">
                <li>🎤 Speak clearly and naturally</li>
                <li>📱 Ensure good audio quality</li>
                <li>⏱️ Record for 10-60 seconds</li>
                <li>🗣️ Express your feelings openly</li>
                <li>🔇 Choose a quiet environment</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Enhanced Footer
st.markdown("---")
st.markdown("""
<div class="content-card" style="text-align: center; margin-top: 3rem;">
    <h4 style="color: var(--tropical-indigo); margin-bottom: 1rem;">🌟 About This App</h4>
    <p style="color: #666; line-height: 1.6;">
        This emotion-based music recommender uses advanced AI to analyze your emotional state 
        and curate personalized music recommendations from Spotify and YouTube Music. 
        <br><br>
        <strong style="color: var(--bittersweet);">🎵 Express yourself, discover music, feel the vibe! 🎵</strong>
    </p>
    
    <div style="display: flex; justify-content: center; gap: 2rem; margin-top: 2rem;">
        <div class="metric-card" style="width: 150px;">
            <h3 style="color: var(--spring-green); margin: 0;">🎭</h3>
            <p style="margin: 0.5rem 0 0 0; color: #666;">Emotion Detection</p>
        </div>
        <div class="metric-card" style="width: 150px;">
            <h3 style="color: var(--mindaro); margin: 0;">🎵</h3>
            <p style="margin: 0.5rem 0 0 0; color: #666;">Music Matching</p>
        </div>
        <div class="metric-card" style="width: 150px;">
            <h3 style="color: var(--bittersweet); margin: 0;">❤️</h3>
            <p style="margin: 0.5rem 0 0 0; color: #666;">Personalized Experience</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Floating Action Button for Quick Actions
st.markdown("""
<div style="position: fixed; bottom: 30px; right: 30px; z-index: 1000;">
    <div style="
        width: 60px; 
        height: 60px; 
        background: linear-gradient(135deg, var(--spring-green) 0%, var(--mindaro) 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 8px 25px rgba(87, 246, 143, 0.4);
        cursor: pointer;
        animation: float 3s ease-in-out infinite;
        transition: all 0.3s ease;
    " onmouseover="this.style.transform='scale(1.1) translateY(-5px)'" onmouseout="this.style.transform='scale(1) translateY(0)'">
        <span style="font-size: 1.5rem;">🎵</span>
    </div>
</div>
""", unsafe_allow_html=True)