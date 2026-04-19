import streamlit as st

def render():
    st.markdown("""
    <h1 style='color:#fff; font-size:2.5rem; margin-bottom:0'>🎬 YT Sentiment Bot</h1>
    <p style='color:#aaa; font-size:1.1rem; margin-top:0.3rem'>
        Analyze YouTube comments · Detect sentiment · Generate AI replies
    </p>
    """, unsafe_allow_html=True)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size:2rem'>🔍</div>
            <h3 style='color:#fff; margin:0.5rem 0 0.2rem'>Fetch Comments</h3>
            <p style='color:#888; font-size:13px'>Pull up to 200 comments from any YouTube video using the Data API v3</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size:2rem'>🧠</div>
            <h3 style='color:#fff; margin:0.5rem 0 0.2rem'>Sentiment Analysis</h3>
            <p style='color:#888; font-size:13px'>VADER + TextBlob classify each comment as Positive, Negative or Neutral</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size:2rem'>🤖</div>
            <h3 style='color:#fff; margin:0.5rem 0 0.2rem'>AI Auto-Replies</h3>
            <p style='color:#888; font-size:13px'>Claude generates smart, context-aware replies for your top comments</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### ⚙️ API Key Setup")
    with st.expander("Enter your API keys here", expanded=True):
        yt_key = st.text_input("YouTube Data API v3 Key", type="password",
                               placeholder="AIza...",
                               value=st.session_state.get("yt_api_key",""))
        if yt_key:
            st.session_state["yt_api_key"] = yt_key

        ant_key = st.text_input("Mistral API Key (for AI replies)", type="password",
                                placeholder="sk-ant-...",
                                value=st.session_state.get("anthropic_key",""))
        if ant_key:
            st.session_state["anthropic_key"] = ant_key

        if yt_key and ant_key:
            st.success("✅ Both keys saved! Head to **Analyzer** to start.")
        elif yt_key:
            st.info("YouTube key saved. Add Mistral key to enable AI replies.")

    st.markdown("### 📋 How it works")
    st.markdown("""
    1. **Enter API keys** above (YouTube key is required, Mistral key is optional)
    2. Go to **🔍 Analyzer** → paste any YouTube video URL
    3. Click **Analyze** — comments are fetched and sentiment is computed
    4. Switch to **📊 Insights** for charts, clusters, and AI-generated replies
    """)

    st.markdown("### 🎓 Tech Stack")
    cols = st.columns(5)
    stack = ["Python 3.11", "Streamlit", "YouTube API v3", "VADER / TextBlob", "Mistral API"]
    for col, item in zip(cols, stack):
        col.markdown(f"<div style='background:#1a1a1a;border:1px solid #2a2a2a;border-radius:8px;padding:8px;text-align:center;color:#ccc;font-size:12px'>{item}</div>", unsafe_allow_html=True)
