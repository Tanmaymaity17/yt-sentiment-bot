# 🎬 YouTube Comment Sentiment + Auto-Reply Bot

A Social Media Analytics project that fetches YouTube comments, analyzes sentiment using NLP, clusters topics, and generates AI-powered replies using Claude.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 📥 Comment Fetcher | Pulls up to 200 top comments via YouTube Data API v3 |
| 🧠 Sentiment Analysis | VADER + TextBlob classify each comment (Positive / Negative / Neutral) |
| 📊 Charts & Insights | Pie chart, histogram, scatter plots, top liked comments |
| ☁️ Word Cloud | Visual word frequency per sentiment filter |
| 🗂 Topic Clusters | K-Means clusters comments into themes using TF-IDF |
| 🤖 AI Replies | Claude API generates context-aware replies with tone control |
| ⬇️ CSV Export | Download full analyzed dataset |

---

## 🛠 Tech Stack

- **Frontend**: Streamlit
- **Data Source**: YouTube Data API v3 (Google)
- **NLP**: VADER Sentiment, TextBlob
- **ML**: Scikit-learn (TF-IDF + K-Means)
- **Visualization**: Plotly, WordCloud, Matplotlib
- **AI Replies**: Anthropic Claude API (claude-sonnet-4)
- **Language**: Python 3.11

---

## 📋 Setup Instructions

### Step 1 — Clone & Install

```bash
git clone <your-repo>
cd yt-sentiment
pip install -r requirements.txt
python -m textblob.download_corpora   # download TextBlob data
```

### Step 2 — Get YouTube API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use existing)
3. Go to **APIs & Services → Enable APIs**
4. Search and enable: **YouTube Data API v3**
5. Go to **Credentials → Create Credentials → API Key**
6. Copy the key

### Step 3 — Get Anthropic API Key (for AI replies)

1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. Create account → Go to **API Keys**
3. Create a new key and copy it

### Step 4 — Add Keys

**Option A** — via `.streamlit/secrets.toml` (recommended):
```toml
YOUTUBE_API_KEY = "AIza..."
ANTHROPIC_API_KEY = "sk-ant-..."
```

**Option B** — via the app's Home page UI (no file editing needed)

### Step 5 — Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501)

---

## 📁 Project Structure

```
yt-sentiment/
├── app.py                  # Main Streamlit app + sidebar routing
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── secrets.toml        # API keys (gitignored)
├── pages/
│   ├── home.py             # Landing page + API key input
│   ├── analyzer.py         # Fetch + analyze comments
│   └── insights.py         # Charts, word cloud, topics, AI replies
└── utils/
    ├── youtube_api.py      # YouTube API client + fetching logic
    ├── sentiment.py        # VADER + TextBlob + K-Means clustering
    └── claude_api.py       # Anthropic Claude API reply generator
```

---

## 🔬 How Sentiment Analysis Works

1. Each comment text is passed to **VADER** (Valence Aware Dictionary and sEntiment Reasoner)
2. VADER returns a compound score from -1.0 (most negative) to +1.0 (most positive)
3. Thresholds: `>= 0.05` → Positive, `<= -0.05` → Negative, else Neutral
4. **TextBlob** adds a subjectivity score (0 = objective, 1 = subjective)

## 🗂 How Topic Clustering Works

1. All comment texts are vectorized using **TF-IDF** (Term Frequency–Inverse Document Frequency)
2. **K-Means** clustering groups them into 4 clusters
3. Top 3 TF-IDF terms per cluster are shown as the topic label

---

## 📊 Sample Output

After running on a tech video:
- 120 comments fetched
- 68% Positive, 18% Negative, 14% Neutral
- Clusters: "great tutorial · helped", "error · fix · problem", "subscribe · channel", "music · background · sound"
- AI replies generated for top 10 comments

---

## ⚠️ Limitations

- YouTube API has a **10,000 unit daily quota** (fetching 100 comments ≈ 1 unit)
- Comments disabled on some videos
- VADER works best with English text
- Claude API calls cost money (very small per reply)

---

## 📝 Documentation Tips (for report)

- Screenshot the sentiment pie chart
- Export the CSV and show it in your report
- Include a table of AI-generated replies vs original comments
- Mention VADER's compound score formula
- Compare sentiment across 2-3 different videos for analysis depth
