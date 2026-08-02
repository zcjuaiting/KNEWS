from sklearn.feature_extraction.text import TfidfVectorizer

from preprocessing import preprocess_to_string

TITLE_WEIGHT = 4
SUMMARY_WEIGHT = 2
CONTENT_WEIGHT = 1


def _weighted_document(article):
    title = preprocess_to_string(article.get("headline") or article.get("title") or "")
    summary = preprocess_to_string(article.get("summary") or "")
    content = preprocess_to_string(article.get("content") or "")

    weighted_parts = []
    weighted_parts.extend([title] * TITLE_WEIGHT)
    weighted_parts.extend([summary] * SUMMARY_WEIGHT)
    weighted_parts.extend([content] * CONTENT_WEIGHT)

    return " ".join(weighted_parts)


def build_index(articles):
    if not articles:
        raise ValueError("Cannot build index: no articles to index.")

    documents = [build_weighted_document(a) for a in articles]

    vectorizer = TfidfVectorizer(
        analyzer="word",
        token_pattern=r"\S+",
        sublinear_tf=True,
        norm="l2",
        lowercase=False,
    )

    document_matrix = vectorizer.fit_transform(documents)

    metadata = []
    for article in articles:
        metadata.append(
            {
                "id": article.get("id", ""),
                "headline": article.get("headline", ""),
                "title": article.get("title", ""),
                "summary": article.get("summary", ""),
                "url": article.get("url", ""),
                "published_date": article.get("published_date"),
                "source": article.get("source", ""),
                "category": article.get("category", ""),
                "author": article.get("author", ""),
            }
        )

    return vectorizer, document_matrix, metadata


def build_weighted_document(article):
    return _weighted_document(article)


def index_stats(document_matrix):
    return {
        "documents": int(document_matrix.shape[0]),
        "terms": int(document_matrix.shape[1]),
        "non_zero": int(document_matrix.nnz),
    }