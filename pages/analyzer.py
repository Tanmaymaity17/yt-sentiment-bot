import streamlit as st
import pandas as pd
from utils.youtube_api import get_youtube_client, extract_video_id, fetch_video_metadata, fetch_comments
from utils.sentiment import analyze_comments_df, get_topic_clusters

def render():
    st.markdown("<h2 style='color:#fff'>🔍 Comment Analyzer</h2>", unsafe_allow_html=True)

    yt = get_youtube_client()
    if not yt:
        st.warning("⚠️ Please enter your YouTube API key on the Home page first.")
        return

    # Input
    url = st.text_input("YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...")
    col1, col2 = st.columns([2, 1])
    with col1:
        max_comments = st.slider("Max comments to fetch", 20, 200, 100, 10)
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        run = st.button("🚀 Analyze", use_container_width=True)

    if not run or not url:
        st.markdown("""
        <div style='margin-top:2rem;padding:2rem;background:#1a1a1a;border-radius:12px;text-align:center;border:1px dashed #333'>
            <p style='color:#666;font-size:15px'>Paste a YouTube URL above and click Analyze</p>
            <p style='color:#444;font-size:13px'>Example: https://www.youtube.com/watch?v=dQw4w9WgXcQ</p>
        </div>
        """, unsafe_allow_html=True)
        return

    video_id = extract_video_id(url)
    if not video_id:
        st.error("Could not extract video ID from that URL. Please check the link.")
        return

    # Fetch metadata
    with st.spinner("Fetching video info..."):
        meta = fetch_video_metadata(yt, video_id)

    if not meta:
        st.error("Video not found or comments are disabled.")
        return

    # Video info card
    col_img, col_info = st.columns([1, 2])
    with col_img:
        st.image(meta["thumbnail"], use_column_width=True)
    with col_info:
        st.markdown(f"<h3 style='color:#fff;margin:0'>{meta['title']}</h3>", unsafe_allow_html=True)
        st.markdown(f"<p style='color:#888'>📺 {meta['channel']} · 📅 {meta['published_at']}</p>", unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        m1.metric("👁 Views", f"{meta['view_count']:,}")
        m2.metric("👍 Likes", f"{meta['like_count']:,}")
        m3.metric("💬 Comments", f"{meta['comment_count']:,}")

    st.markdown("---")

    # Fetch & analyze comments
    with st.spinner(f"Fetching up to {max_comments} comments..."):
        try:
            comments = fetch_comments(yt, video_id, max_comments)
        except Exception as e:
            st.error(f"Error fetching comments: {e}")
            return

    if not comments:
        st.warning("No comments found for this video.")
        return

    with st.spinner("Running sentiment analysis..."):
        df = analyze_comments_df(comments)

    with st.spinner("Clustering topics..."):
        try:
            df, cluster_labels = get_topic_clusters(df)
        except Exception:
            df["cluster"] = 0
            df["topic"] = "general"
            cluster_labels = {0: "general"}

    # Save to session
    st.session_state["df"] = df
    st.session_state["meta"] = meta
    st.session_state["cluster_labels"] = cluster_labels

    # Summary metrics
    st.markdown("### 📊 Sentiment Summary")
    total = len(df)
    pos = (df["label"] == "Positive").sum()
    neg = (df["label"] == "Negative").sum()
    neu = (df["label"] == "Neutral").sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Comments", total)
    c2.metric("😊 Positive", f"{pos} ({pos*100//total}%)")
    c3.metric("😠 Negative", f"{neg} ({neg*100//total}%)")
    c4.metric("😐 Neutral", f"{neu} ({neu*100//total}%)")

    st.success(f"✅ Analysis complete! Go to **📊 Insights** for full charts and AI replies.")

    # Preview table
    st.markdown("### 🗂 Comment Preview")
    display_cols = ["author", "text", "label", "emoji", "compound", "likes"]
    st.dataframe(
        df[display_cols].rename(columns={
            "author": "Author", "text": "Comment", "label": "Sentiment",
            "emoji": "", "compound": "Score", "likes": "👍"
        }),
        use_container_width=True,
        height=350
    )

    # Export
    csv = df.to_csv(index=False).encode()
    st.download_button("⬇️ Download CSV", csv, "yt_comments_sentiment.csv", "text/csv")
