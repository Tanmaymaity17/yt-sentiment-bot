import streamlit as st

def get_api_key():
    return st.secrets.get("MISTRAL_API_KEY") or st.session_state.get("mistral_key", "")

def generate_reply(comment_text: str, sentiment_label: str, video_title: str, tone: str = "friendly") -> str:
    """Generate a reply using Mistral API (free tier)."""
    import requests

    api_key = get_api_key()
    if not api_key:
        return "⚠️ Add your Mistral API key in Settings to enable AI replies."

    tone_map = {
        "friendly": "warm, friendly, and conversational",
        "professional": "professional and informative",
        "humorous": "light-hearted and witty",
    }

    prompt = f"""You are a YouTube creator replying to a comment on your video: "{video_title}".

Comment: "{comment_text}"
Sentiment: {sentiment_label}

Write a short, genuine reply (2-3 sentences max) in a {tone_map.get(tone, 'friendly')} tone.
- Positive comment → thank them warmly
- Negative comment → stay calm, acknowledge, offer value
- Neutral → engage and invite discussion

Reply with only the response text."""

    response = requests.post(
        "https://api.mistral.ai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "mistral-small-latest",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 150
        }
    )
    data = response.json()

    # Debug: show what Mistral actually returned
    if "choices" not in data:
        error_msg = data.get("message", str(data))
        return f"⚠️ API Error: {error_msg}"

    return data["choices"][0]["message"]["content"].strip()

def generate_bulk_replies(df, video_title: str, tone: str = "friendly", max_replies: int = 10):
    """Generate replies for top comments by likes."""
    api_key = get_api_key()
    if not api_key:
        return df

    top = df.nlargest(max_replies, "likes").copy()
    replies = []
    for _, row in top.iterrows():
        try:
            reply = generate_reply(row["text"], row["label"], video_title, tone)
        except Exception as e:
            reply = f"Could not generate reply: {e}"
        replies.append(reply)
    top["ai_reply"] = replies
    return top
