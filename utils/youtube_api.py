from googleapiclient.discovery import build
import streamlit as st

def get_youtube_client():
    api_key = st.secrets.get("YOUTUBE_API_KEY") or st.session_state.get("yt_api_key", "")
    if not api_key:
        return None
    return build("youtube", "v3", developerKey=api_key)

def extract_video_id(url: str) -> str:
    """Extract video ID from various YouTube URL formats."""
    import re
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11})",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
        r"embed\/([0-9A-Za-z_-]{11})"
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    # If it's already an ID
    if len(url) == 11:
        return url
    return None

def fetch_video_metadata(youtube, video_id: str) -> dict:
    """Fetch title, channel, stats for a video."""
    resp = youtube.videos().list(
        part="snippet,statistics",
        id=video_id
    ).execute()
    if not resp["items"]:
        return {}
    item = resp["items"][0]
    snippet = item["snippet"]
    stats = item.get("statistics", {})
    return {
        "title": snippet["title"],
        "channel": snippet["channelTitle"],
        "published_at": snippet["publishedAt"][:10],
        "description": snippet.get("description", "")[:300],
        "thumbnail": snippet["thumbnails"]["medium"]["url"],
        "view_count": int(stats.get("viewCount", 0)),
        "like_count": int(stats.get("likeCount", 0)),
        "comment_count": int(stats.get("commentCount", 0)),
    }

def fetch_comments(youtube, video_id: str, max_comments: int = 100) -> list:
    """Fetch top-level comments for a video."""
    comments = []
    next_page = None

    while len(comments) < max_comments:
        kwargs = dict(
            part="snippet",
            videoId=video_id,
            maxResults=min(100, max_comments - len(comments)),
            order="relevance",
            textFormat="plainText"
        )
        if next_page:
            kwargs["pageToken"] = next_page

        resp = youtube.commentThreads().list(**kwargs).execute()
        for item in resp.get("items", []):
            c = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "author": c["authorDisplayName"],
                "text": c["textDisplay"],
                "likes": c["likeCount"],
                "published_at": c["publishedAt"][:10],
            })

        next_page = resp.get("nextPageToken")
        if not next_page:
            break

    return comments
