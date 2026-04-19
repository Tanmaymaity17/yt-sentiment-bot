from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
import pandas as pd

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text: str) -> dict:
    """Run VADER + TextBlob sentiment on a comment."""
    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        label = "Positive"
        emoji = "😊"
    elif compound <= -0.05:
        label = "Negative"
        emoji = "😠"
    else:
        label = "Neutral"
        emoji = "😐"

    # TextBlob subjectivity
    blob = TextBlob(text)
    subjectivity = round(blob.sentiment.subjectivity, 2)

    return {
        "label": label,
        "emoji": emoji,
        "compound": round(compound, 3),
        "positive": round(scores["pos"], 3),
        "negative": round(scores["neg"], 3),
        "neutral": round(scores["neu"], 3),
        "subjectivity": subjectivity,
    }

def analyze_comments_df(comments: list) -> pd.DataFrame:
    """Add sentiment columns to a list of comment dicts."""
    df = pd.DataFrame(comments)
    sentiments = df["text"].apply(analyze_sentiment)
    sentiment_df = pd.DataFrame(list(sentiments))
    return pd.concat([df, sentiment_df], axis=1)

def get_topic_clusters(df: pd.DataFrame, n_clusters: int = 4) -> pd.DataFrame:
    """Simple keyword-based topic clustering."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans

    if len(df) < n_clusters:
        n_clusters = max(2, len(df) // 2)

    vectorizer = TfidfVectorizer(max_features=200, stop_words="english")
    X = vectorizer.fit_transform(df["text"])

    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df = df.copy()
    df["cluster"] = km.fit_predict(X)

    # Get top keywords per cluster
    terms = vectorizer.get_feature_names_out()
    cluster_labels = {}
    for i in range(n_clusters):
        center = km.cluster_centers_[i]
        top_indices = center.argsort()[-3:][::-1]
        cluster_labels[i] = " · ".join(terms[j] for j in top_indices)

    df["topic"] = df["cluster"].map(cluster_labels)
    return df, cluster_labels
