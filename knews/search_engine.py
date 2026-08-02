import time

from sklearn.metrics.pairwise import cosine_similarity

from preprocessing import preprocess_to_string

SORT_RELEVANCE = "relevance"
SORT_ALPHA = "alphabetical"
SORT_NEWEST = "newest"

VALID_SORTS = {SORT_RELEVANCE, SORT_ALPHA, SORT_NEWEST}


def _has_valid_dates(metadata):
    return any(m.get("published_date") for m in metadata)


def search(
    query,
    vectorizer,
    document_matrix,
    metadata,
    source=None,
    category=None,
    sort_by=SORT_RELEVANCE,
    top_k=20,
):
    start = time.perf_counter()

    processed_query = preprocess_to_string(query)

    query_vector = vectorizer.transform([processed_query])

    scores = cosine_similarity(query_vector, document_matrix).flatten()

    candidates = []
    for idx, score in enumerate(scores):
        if score <= 0:
            continue
        candidates.append((idx, float(score)))

    if source:
        source_lower = source.strip().lower()
        candidates = [
            (idx, score)
            for idx, score in candidates
            if metadata[idx].get("source", "").lower() == source_lower
        ]

    if category:
        category_lower = category.strip().lower()
        candidates = [
            (idx, score)
            for idx, score in candidates
            if metadata[idx].get("category", "").lower() == category_lower
        ]

    if sort_by == SORT_ALPHA:
        candidates.sort(
            key=lambda pair: metadata[pair[0]].get("headline", "").lower()
        )
    elif sort_by == SORT_NEWEST:
        def _date_key(pair):
            date_str = metadata[pair[0]].get("published_date")
            if not date_str:
                return ""
            return date_str

        candidates.sort(key=_date_key, reverse=True)
    else:
        candidates.sort(key=lambda pair: pair[1], reverse=True)

    results = []
    for idx, score in candidates[:top_k]:
        meta = metadata[idx]
        results.append(
            {
                "id": meta.get("id", ""),
                "headline": meta.get("headline", ""),
                "title": meta.get("title", ""),
                "summary": meta.get("summary", ""),
                "url": meta.get("url", ""),
                "published_date": meta.get("published_date"),
                "source": meta.get("source", ""),
                "category": meta.get("category", ""),
                "author": meta.get("author", ""),
                "relevance": round(score * 100, 1),
            }
        )

    elapsed = time.perf_counter() - start

    return {
        "results": results,
        "total": len(results),
        "execution_time": round(elapsed, 4),
        "query": query,
        "has_dates": _has_valid_dates(metadata),
    }


def get_available_sources(metadata):
    return sorted({m.get("source", "") for m in metadata if m.get("source")})


def get_available_categories(metadata):
    return sorted({m.get("category", "") for m in metadata if m.get("category")})