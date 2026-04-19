import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from utils.claude_api import generate_reply, generate_bulk_replies

DARK = "#111111"
COLORS = {"Positive": "#22c55e", "Negative": "#ef4444", "Neutral": "#f59e0b"}

def render():
    st.markdown("<h2 style='color:#fff'>📊 Insights & AI Replies</h2>", unsafe_allow_html=True)

    if "df" not in st.session_state:
        st.info("Run the analyzer first — go to 🔍 Analyzer and paste a YouTube URL.")
        return

    df = st.session_state["df"]
    meta = st.session_state["meta"]
    cluster_labels = st.session_state.get("cluster_labels", {})

    st.markdown(f"<p style='color:#888'>Analyzing: <b style='color:#fff'>{meta['title']}</b></p>", unsafe_allow_html=True)
    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(["📈 Charts", "☁️ Word Cloud", "🗂 Topic Clusters", "🤖 AI Replies"])

    # --- CHARTS ---
    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Sentiment Distribution")
            counts = df["label"].value_counts().reset_index()
            counts.columns = ["Sentiment", "Count"]
            fig = px.pie(counts, names="Sentiment", values="Count",
                         color="Sentiment", color_discrete_map=COLORS,
                         hole=0.45)
            fig.update_layout(paper_bgcolor=DARK, plot_bgcolor=DARK,
                              font_color="#fff", legend_font_color="#aaa",
                              margin=dict(t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("#### Compound Score Distribution")
            fig2 = px.histogram(df, x="compound", nbins=30,
                                color="label", color_discrete_map=COLORS,
                                labels={"compound": "Sentiment Score", "count": "Comments"})
            fig2.update_layout(paper_bgcolor=DARK, plot_bgcolor="#1a1a1a",
                               font_color="#fff", showlegend=True,
                               margin=dict(t=10, b=10))
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("#### Top 10 Most Liked Comments by Sentiment")
        top10 = df.nlargest(10, "likes")[["author", "text", "label", "compound", "likes"]]
        fig3 = px.bar(top10, x="likes", y="author", color="label",
                      color_discrete_map=COLORS, orientation="h",
                      hover_data=["text", "compound"],
                      labels={"likes": "👍 Likes", "author": "Commenter"})
        fig3.update_layout(paper_bgcolor=DARK, plot_bgcolor="#1a1a1a",
                           font_color="#fff", margin=dict(t=10, b=10),
                           yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig3, use_container_width=True)

        st.markdown("#### Subjectivity vs Sentiment Score")
        fig4 = px.scatter(df, x="compound", y="subjectivity", color="label",
                          color_discrete_map=COLORS, hover_data=["text", "author"],
                          labels={"compound": "Sentiment Score", "subjectivity": "Subjectivity"})
        fig4.update_layout(paper_bgcolor=DARK, plot_bgcolor="#1a1a1a",
                           font_color="#fff", margin=dict(t=10, b=10))
        st.plotly_chart(fig4, use_container_width=True)

    # --- WORD CLOUD ---
    with tab2:
        st.markdown("#### Word Cloud by Sentiment")
        wc_filter = st.selectbox("Filter by", ["All", "Positive", "Negative", "Neutral"])
        filtered = df if wc_filter == "All" else df[df["label"] == wc_filter]
        text = " ".join(filtered["text"].dropna().tolist())

        if not text.strip():
            st.warning("No text to generate word cloud.")
        else:
            wc = WordCloud(width=800, height=400, background_color="#111",
                           colormap="RdYlGn" if wc_filter != "Negative" else "Reds",
                           max_words=100).generate(text)
            fig_wc, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wc, interpolation="bilinear")
            ax.axis("off")
            fig_wc.patch.set_facecolor("#111")
            st.pyplot(fig_wc)

    # --- TOPIC CLUSTERS ---
    with tab3:
        st.markdown("#### Comment Topic Clusters")
        if "topic" not in df.columns:
            st.info("Topic clustering unavailable (need sklearn).")
        else:
            for cluster_id, label in cluster_labels.items():
                cluster_df = df[df["cluster"] == cluster_id]
                sent_counts = cluster_df["label"].value_counts()
                dominant = sent_counts.idxmax() if len(sent_counts) else "Neutral"
                color = {"Positive": "🟢", "Negative": "🔴", "Neutral": "🟡"}.get(dominant, "⚪")

                with st.expander(f"{color} Cluster {cluster_id+1}: **{label}** — {len(cluster_df)} comments"):
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Comments", len(cluster_df))
                    c2.metric("Dominant Sentiment", dominant)
                    c3.metric("Avg Score", round(cluster_df["compound"].mean(), 3))
                    st.dataframe(cluster_df[["author","text","label","compound"]].head(5),
                                 use_container_width=True)

    # --- AI REPLIES ---
    with tab4:
        st.markdown("#### 🤖 AI-Generated Replies (powered by Claude)")

        tone = st.selectbox("Reply tone", ["friendly", "professional", "humorous"])
        n_replies = st.slider("Number of top comments to reply to", 3, 20, 5)

        if st.button("✨ Generate Bulk Replies", use_container_width=True):
            with st.spinner("Claude is writing replies..."):
                replied_df = generate_bulk_replies(df, meta["title"], tone, n_replies)
            st.session_state["replied_df"] = replied_df
            st.success("Replies generated!")

        if "replied_df" in st.session_state:
            replied_df = st.session_state["replied_df"]
            for _, row in replied_df.iterrows():
                emoji = row.get("emoji", "")
                with st.container():
                    st.markdown(f"""
                    <div style='background:#1a1a1a;border:1px solid #2a2a2a;border-radius:10px;padding:1rem;margin-bottom:0.75rem'>
                        <p style='color:#aaa;font-size:12px;margin:0'>💬 <b style='color:#ddd'>{row['author']}</b> · {emoji} {row['label']} · Score: {row['compound']}</p>
                        <p style='color:#fff;margin:0.5rem 0'>{row['text']}</p>
                        <hr style='border-color:#2a2a2a;margin:0.5rem 0'>
                        <p style='color:#aaa;font-size:12px;margin:0'>🤖 AI Reply:</p>
                        <p style='color:#22c55e;margin:0.3rem 0'>{row['ai_reply']}</p>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🖊 Single Comment Reply")
        custom_comment = st.text_area("Paste any comment to get a reply")
        custom_sentiment = st.selectbox("Sentiment of this comment", ["Positive", "Neutral", "Negative"])
        if st.button("Generate Reply"):
            with st.spinner("Generating..."):
                reply = generate_reply(custom_comment, custom_sentiment, meta["title"], tone)
            st.markdown(f"""
            <div style='background:#1a1a1a;border:1px solid #22c55e;border-radius:10px;padding:1rem'>
                <p style='color:#22c55e;margin:0'>🤖 {reply}</p>
            </div>
            """, unsafe_allow_html=True)
