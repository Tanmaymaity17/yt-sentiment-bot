import streamlit as st
from pages import home, analyzer, insights

st.set_page_config(
    page_title="YT Sentiment Bot",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    [data-testid="stSidebar"] { background: #0f0f0f; }
    [data-testid="stSidebar"] .stRadio label { color: #aaa; font-size: 14px; }
    .main { background: #111; }
    h1, h2, h3 { color: #fff; }
    .metric-card {
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .stButton button {
        background: #ff0000;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }
    .stButton button:hover { background: #cc0000; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🎬 YT Sentiment Bot")
    st.markdown("---")
    page = st.radio("Navigate", ["🏠 Home", "🔍 Analyzer", "📊 Insights"])
    st.markdown("---")
    st.markdown("<small style='color:#555'>Social Media Analytics Project</small>", unsafe_allow_html=True)

if page == "🏠 Home":
    home.render()
elif page == "🔍 Analyzer":
    analyzer.render()
elif page == "📊 Insights":
    insights.render()
