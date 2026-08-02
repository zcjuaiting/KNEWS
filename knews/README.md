# KNEWS

> **Know More. Understand Better.**

KNEWS is a Philippine political news search engine that helps users quickly search trusted news articles using classical Information Retrieval techniques — **TF-IDF** and **Cosine Similarity**.

---

## Project Overview

KNEWS crawls trusted Philippine news organizations via RSS feeds, preprocesses and indexes their articles, then allows users to search using TF-IDF vectorization and cosine similarity ranking. The project demonstrates the complete Information Retrieval pipeline from crawling through ranking and search results.

The application is built with Python, Flask, and scikit-learn, and is deployable on Render.

---

## Features

- **Real news crawling** — Collects articles from 5 trusted Philippine news organizations via RSS feeds (no fake data, no placeholder URLs).
- **Automatic categorization** — Articles are assigned to 15 categories (Politics, Government, Elections, Economy, Infrastructure, Transportation, Healthcare, Education, Environment, National Security, Foreign Affairs, Technology, Energy, Agriculture, Disaster Response) via keyword matching.
- **Complete preprocessing pipeline** — Lowercasing, punctuation removal, stopword removal, whitespace cleanup, and tokenization applied consistently to documents and queries.
- **Weighted TF-IDF indexing** — Title ×4, Summary ×2, Content ×1 field weighting for higher search precision.
- **Cosine similarity ranking** — Queries are transformed into the same TF-IDF vector space and ranked by cosine similarity.
- **Search filters** — Filter by source and category; sort by relevance, alphabetical, or newest (only when verifiable publication dates exist).
- **Search analytics** — SQLite-backed dashboard tracking total searches, average search time, zero-result searches, most searched queries, recent searches, and top clicked results.
- **Graceful error handling** — Never crashes if a news source is offline, an RSS feed fails, no results exist, or `articles.json` is empty.
- **Responsive premium UI** — Navy blue / maroon / white theme inspired by Reuters, Bloomberg, and government dashboards. Built with Bootstrap 5, Inter, and Manrope.

---

## Information Retrieval Pipeline

```
Web Sources
        │
        ▼
Crawler
        │
        ▼
Parser
        │
        ▼
articles.json
        │
        ▼
Preprocessing
        │
        ▼
TF-IDF Index
        │
        ▼
Cosine Similarity
        │
        ▼
Ranking
        │
        ▼
Search Results
```

Each stage is implemented as a separate, modular Python module.

---

## Installation

### Prerequisites

- Python 3.11 (recommended for Render deployment; 3.12 works locally)
- pip

### Setup

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd KNEWS

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Crawl articles (generates data/articles.json)
python crawler.py

# 5. Run the application
python app.py
```

The app will be available at `http://localhost:5000`.

---

## Running Locally

```bash
# Crawl fresh articles
python crawler.py

# Start the Flask development server
python app.py
```

### Routes

| Route       | Description                                    |
|-------------|------------------------------------------------|
| `/`         | Homepage with hero, search bar, and info cards |
| `/search`   | Search results with TF-IDF + cosine ranking    |
| `/analytics`| Search analytics dashboard                     |
| `/health`   | Health check endpoint                          |

---

## Deployment on Render

1. Push the repository to GitHub.
2. In Render, create a **New Web Service** and connect your repository.
3. Render will automatically detect `render.yaml` and use the following configuration:

   - **Build Command:** `pip install -r requirements.txt && python crawler.py`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Runtime:** Python 3.11

4. Your KNEWS instance is live.

> **The crawler runs automatically on every deploy.** The build command installs
> dependencies and then executes `crawler.py`, which fetches fresh articles from
> the RSS feeds and writes `data/articles.json`. The `app.py` startup then loads
> that file and builds the TF-IDF index. If a source is temporarily offline, the
> crawler skips it gracefully and the deploy still succeeds.
>
> To refresh the article database again without redeploying, you can still run
> `python crawler.py` manually from the Render shell.

> **Note:** The `instance/` folder (SQLite analytics database) is created automatically at runtime and is excluded from version control via `.gitignore`.

---

## Technologies Used

| Technology      | Purpose                                   |
|-----------------|-------------------------------------------|
| Python 3.11     | Core language                             |
| Flask           | Web framework                            |
| scikit-learn    | TF-IDF vectorization & cosine similarity  |
| feedparser      | RSS feed parsing                          |
| requests        | HTTP fetching of feeds                    |
| BeautifulSoup   | HTML cleaning of article text             |
| SQLite          | Search analytics storage                  |
| Gunicorn        | Production WSGI server (Render)           |
| Bootstrap 5     | Responsive UI framework                   |
| Inter / Manrope | Typography                                |

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Web Sources                          │
│   GMA News · ABS-CBN · Rappler · Inquirer · Manila Times    │
└──────────────────────────┬──────────────────────────────────┘
                           │ RSS feeds
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                        crawler.py                           │
│   Fetch feeds → parse entries → extract metadata → save     │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                     data/articles.json                      │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                     preprocessing.py                        │
│   lowercase → strip HTML → remove punctuation → stopwords   │
│   → whitespace cleanup → tokenization                       │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                        indexer.py                           │
│   Weighted TF-IDF (Title×4, Summary×2, Content×1)           │
│   → TfidfVectorizer → document-term matrix                  │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      search_engine.py                       │
│   Preprocess query → transform → cosine similarity → rank   │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                          app.py                             │
│   Flask routes: / , /search , /analytics , /click           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      database.py                            │
│   SQLite analytics: searches, clicks                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Folder Structure

```
KNEWS/
│
├── app.py                 # Flask application (routes, index loading)
├── crawler.py             # RSS crawler for Philippine news sources
├── preprocessing.py       # Text preprocessing pipeline
├── indexer.py             # Weighted TF-IDF index builder
├── search_engine.py       # Cosine similarity ranking + filters
├── database.py            # SQLite search analytics
│
├── requirements.txt       # Python dependencies
├── render.yaml            # Render deployment config
├── Procfile               # Gunicorn start command
├── README.md              # This file
│
├── data/
│   └── articles.json      # Crawled articles (generated)
│
├── static/
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   └── js/
│       └── script.js      # UI-only JavaScript
│
├── templates/
│   ├── base.html          # Base layout (navbar, footer)
│   ├── index.html         # Homepage
│   ├── results.html       # Search results
│   └── analytics.html     # Analytics dashboard
│
└── instance/              # SQLite database (auto-created, gitignored)
```

---

## Future Improvements

- **Full-text article content** — Extend the crawler to fetch full article bodies (not just RSS summaries) for richer indexing.
- **Incremental crawling** — Add scheduled crawling to keep the index fresh.
- **Query expansion** — Implement synonym expansion and relevance feedback.
- **BM25 ranking** — Add BM25 as an alternative ranking model for comparison.
- **Pagination** — Add pagination for large result sets.
- **Advanced analytics** — Add click-through rate (CTR) and query suggestion charts.
- **Docker support** — Provide a `Dockerfile` for containerized deployment.
- **Search history per user** — Add user sessions to personalize analytics.

---

## License

This project is for academic / educational purposes as a final Information Retrieval project. All article content belongs to their respective publishers.