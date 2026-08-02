import json
import os
import re
import time
from datetime import datetime

import feedparser
import requests
from bs4 import BeautifulSoup

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ARTICLES_PATH = os.path.join(DATA_DIR, "articles.json")

REQUEST_TIMEOUT = 15

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36 KNEWS-Crawler/1.0"
    )
}

SOURCES = [
    {
        "name": "GMA News",
        "feeds": [
            "https://www.gmanetwork.com/news/rss/nation",
            "https://www.gmanetwork.com/news/rss/politics",
        ],
        "domain": "gmanetwork.com",
    },
    {
        "name": "ABS-CBN News",
        "feeds": [
            "https://news.abs-cbn.com/feed",
        ],
        "domain": "abs-cbn.com",
    },
    {
        "name": "Rappler",
        "feeds": [
            "https://www.rappler.com/philippines/feed/",
        ],
        "domain": "rappler.com",
    },
    {
        "name": "Philippine Daily Inquirer",
        "feeds": [
            "https://newsinfo.inquirer.net/feed",
        ],
        "domain": "inquirer.net",
    },
    {
        "name": "The Manila Times",
        "feeds": [
            "https://www.manilatimes.net/rss/feed/",
        ],
        "domain": "manilatimes.net",
    },
]

CATEGORY_KEYWORDS = {
    "Politics": [
        "politics", "political", "senate", "congress", "house of representatives",
        "senator", "congressman", "lawmaker", "legislature", "legislative",
        "bill", "veto", "impeachment", "partylist", "party-list", "coalition",
        "administration", "opposition", "campaign", "rally", "vote",
    ],
    "Government": [
        "government", "governance", "bureaucracy", "civil service", "agency",
        "department", "executive order", "memorandum", "policy", "regulation",
        "compliance", "public service", "local government", "lgu", "barangay",
        "provincial", "municipal", "city hall", "palace", "malacanang",
    ],
    "Elections": [
        "election", "elections", "electoral", "ballot", "poll", "polls",
        "voter", "voters", "voting", "comelec", "precinct", "candidate",
        "candidacy", "certificate of candidacy", "proclamation", "reelection",
    ],
    "Economy": [
        "economy", "economic", "gdp", "inflation", "peso", "currency",
        "exchange rate", "interest rate", "central bank", "bangkong sentral",
        "fiscal", "monetary", "budget", "deficit", "surplus", "trade",
        "export", "import", "investment", "investor", "stock market", "psei",
        "business", "commerce", "recession", "growth", "unemployment",
    ],
    "Infrastructure": [
        "infrastructure", "construction", "build", "building", "project",
        "public works", "dpwh", "bridge", "highway", "expressway", "tollway",
        "airport", "seaport", "port", "terminal", "dam", "irrigation",
        "flood control", "public works", "nlex", "slex", "cavitex",
    ],
    "Transportation": [
        "transport", "transportation", "traffic", "commuter", "commuters",
        "jeepney", "bus", "train", "lrt", "mrt", "pnr", "rail", "railway",
        "airline", "flight", "aviation", "maritime", "ferry", "vehicle",
        "license", "ltfrb", "ltob", "doTr", "road safety", "toll",
    ],
    "Healthcare": [
        "health", "healthcare", "hospital", "clinic", "doctor", "physician",
        "nurse", "patient", "disease", "virus", "pandemic", "epidemic",
        "vaccine", "vaccination", "medicine", "pharmaceutical", "doh",
        "philhealth", "medical", "treatment", "covid", "dengue", "flu",
    ],
    "Education": [
        "education", "school", "schools", "student", "students", "teacher",
        "teachers", "university", "college", "deped", "ched", "curriculum",
        "k-12", "k to 12", "classroom", "enrollment", "scholarship",
        "academic", "learning", "tuition", "graduation",
    ],
    "Environment": [
        "environment", "climate", "climate change", "global warming", "pollution",
        "deforestation", "forest", "wildlife", "biodiversity", "conservation",
        "renewable", "sustainability", "sustainable", "denr", "carbon",
        "emissions", "plastic", "waste", "recycling", "ecological",
    ],
    "National Security": [
        "security", "national security", "defense", "military", "army",
        "navy", "air force", "soldier", "troops", "terrorism", "terrorist",
        "insurgency", "rebel", "rebellion", "martial law", "afp", "pnp",
        "coast guard", "border", "intelligence", "surveillance",
    ],
    "Foreign Affairs": [
        "foreign", "diplomatic", "diplomacy", "ambassador", "embassy",
        "consulate", "treaty", "alliance", "international", "united nations",
        "asean", "china", "united states", "japan", "australia", "europe",
        "bilateral", "multilateral", "overseas", "migration", "deportation",
    ],
    "Technology": [
        "technology", "tech", "digital", "internet", "cyber", "cybersecurity",
        "software", "hardware", "artificial intelligence", "ai", "data",
        "privacy", "online", "social media", "facebook", "google", "smartphone",
        "gadget", "innovation", "startup", "telecom", "broadband",
    ],
    "Energy": [
        "energy", "electricity", "power", "electric", "oil", "fuel", "gas",
        "petroleum", "coal", "solar", "wind", "geothermal", "hydropower",
        "nuclear", "grid", "blackout", "brownout", "rate", "meralco",
        "doe", "energy department", "renewable energy",
    ],
    "Agriculture": [
        "agriculture", "agricultural", "farm", "farmer", "farmers", "crop",
        "crops", "rice", "corn", "palay", "harvest", "livestock", "fishery",
        "fisheries", "fishing", "agri", "sugar", "coconut", "banana",
        "fertilizer", "irrigation", "food security",
    ],
    "Disaster Response": [
        "disaster", "typhoon", "storm", "earthquake", "flood", "flooding",
        "landslide", "volcano", "eruption", "tsunami", "evacuation",
        "evacuee", "relief", "rescue", "emergency", "calamity", "damage",
        "victims", "ndrrmc", "pagasa", "red cross", "shelter",
    ],
}

DEFAULT_CATEGORY = "Politics"


def _clean_text(text):
    if not text:
        return ""
    soup = BeautifulSoup(text, "html.parser")
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()


def _parse_date(value):
    if not value:
        return None
    try:
        dt = datetime(*value[:6])
        return dt.isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def _is_valid_url(url, domain):
    if not url:
        return False
    if not url.startswith(("http://", "https://")):
        return False
    return domain in url


def categorize_article(headline, summary):
    text = f"{headline} {summary}".lower()

    best_category = DEFAULT_CATEGORY
    best_score = 0

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > best_score:
            best_score = score
            best_category = category

    return best_category


def fetch_feed(feed_url):
    try:
        resp = requests.get(feed_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        if feed.bozo and not feed.entries:
            print(f"  [warn] Malformed feed (no entries): {feed_url}")
            return None
        return feed
    except requests.RequestException as exc:
        print(f"  [warn] Could not fetch {feed_url}: {exc}")
        return None
    except Exception as exc:
        print(f"  [warn] Unexpected error parsing {feed_url}: {exc}")
        return None


def extract_articles_from_feed(feed, source_name, domain):
    articles = []
    seen_urls = set()

    for entry in feed.entries:
        url = entry.get("link", "")
        if not _is_valid_url(url, domain):
            continue
        if url in seen_urls:
            continue
        seen_urls.add(url)

        headline = _clean_text(entry.get("title", ""))

        summary = _clean_text(entry.get("summary", ""))
        if not summary and entry.get("content"):
            summary = _clean_text(entry["content"][0].get("value", ""))

        author = ""
        if entry.get("author"):
            author = _clean_text(entry["author"])
        elif entry.get("authors"):
            author = _clean_text(entry["authors"][0].get("name", ""))

        pub_date = _parse_date(entry.get("published_parsed") or entry.get("updated_parsed"))

        category = categorize_article(headline, summary)

        articles.append(
            {
                "id": url,
                "headline": headline,
                "title": headline,
                "summary": summary,
                "content": summary,
                "url": url,
                "published_date": pub_date,
                "source": source_name,
                "category": category,
                "author": author,
            }
        )

    return articles


def crawl_all_sources():
    all_articles = []
    seen_urls = set()

    for source in SOURCES:
        name = source["name"]
        domain = source["domain"]
        print(f"[crawl] Fetching {name} ...")

        for feed_url in source["feeds"]:
            feed = fetch_feed(feed_url)
            if feed is None:
                continue

            articles = extract_articles_from_feed(feed, name, domain)
            for article in articles:
                if article["url"] not in seen_urls:
                    seen_urls.add(article["url"])
                    all_articles.append(article)

            print(f"  -> {len(articles)} articles from {feed_url}")

        time.sleep(1)

    print(f"\n[crawl] Total unique articles collected: {len(all_articles)}")
    return all_articles


def save_articles(articles):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(ARTICLES_PATH, "w", encoding="utf-8") as fh:
        json.dump(articles, fh, ensure_ascii=False, indent=2)
    print(f"[crawl] Saved {len(articles)} articles to {ARTICLES_PATH}")


def load_articles():
    if not os.path.exists(ARTICLES_PATH):
        return []
    try:
        with open(ARTICLES_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (json.JSONDecodeError, OSError):
        return []


def main():
    print("=" * 60)
    print("KNEWS Crawler")
    print("=" * 60)
    articles = crawl_all_sources()
    save_articles(articles)
    print("[crawl] Done.")


if __name__ == "__main__":
    main()