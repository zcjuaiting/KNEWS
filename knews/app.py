import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request

import database
import search_engine
from crawler import load_articles
from indexer import build_index, index_stats


def create_app():
    app = Flask(__name__)

    app.config["JSON_SORT_KEYS"] = False

    @app.context_processor
    def inject_now_year():
        return {"now_year": datetime.now().year}

    database.init_db()

    articles = load_articles()
    app.config["ARTICLES"] = articles

    if articles:
        try:
            vectorizer, document_matrix, metadata = build_index(articles)
            app.config["VECTORIZER"] = vectorizer
            app.config["DOCUMENT_MATRIX"] = document_matrix
            app.config["METADATA"] = metadata
            app.config["INDEX_STATS"] = index_stats(document_matrix)
        except ValueError:
            app.config["VECTORIZER"] = None
            app.config["DOCUMENT_MATRIX"] = None
            app.config["METADATA"] = []
            app.config["INDEX_STATS"] = {"documents": 0, "terms": 0, "non_zero": 0}
    else:
        app.config["VECTORIZER"] = None
        app.config["DOCUMENT_MATRIX"] = None
        app.config["METADATA"] = []
        app.config["INDEX_STATS"] = {"documents": 0, "terms": 0, "non_zero": 0}

    register_routes(app)

    return app


def register_routes(app):

    @app.route("/")
    def index():
        stats = app.config.get("INDEX_STATS", {})
        return render_template(
            "index.html",
            article_count=stats.get("documents", 0),
            term_count=stats.get("terms", 0),
        )

    @app.route("/search")
    def search():
        query = request.args.get("q", "").strip()
        source = request.args.get("source", "").strip() or None
        category = request.args.get("category", "").strip() or None
        sort_by = request.args.get("sort", search_engine.SORT_RELEVANCE)

        if sort_by not in search_engine.VALID_SORTS:
            sort_by = search_engine.SORT_RELEVANCE

        vectorizer = app.config.get("VECTORIZER")
        document_matrix = app.config.get("DOCUMENT_MATRIX")
        metadata = app.config.get("METADATA", [])

        if vectorizer is None or document_matrix is None or not metadata:
            return render_template(
                "results.html",
                query=query,
                results=[],
                total=0,
                execution_time=0.0,
                has_dates=False,
                sources=[],
                categories=[],
                selected_source=source,
                selected_category=category,
                selected_sort=sort_by,
                error="No articles are available yet. Please run the crawler to build the index.",
            )

        result = search_engine.search(
            query,
            vectorizer,
            document_matrix,
            metadata,
            source=source,
            category=category,
            sort_by=sort_by,
            top_k=20,
        )

        database.record_search(query, result["total"], result["execution_time"])

        return render_template(
            "results.html",
            query=query,
            results=result["results"],
            total=result["total"],
            execution_time=result["execution_time"],
            has_dates=result["has_dates"],
            sources=search_engine.get_available_sources(metadata),
            categories=search_engine.get_available_categories(metadata),
            selected_source=source,
            selected_category=category,
            selected_sort=sort_by,
            error=None,
        )

    @app.route("/analytics")
    def analytics():
        summary = database.get_analytics_summary()
        return render_template("analytics.html", summary=summary)

    @app.route("/click", methods=["POST"])
    def click():
        data = request.get_json(silent=True) or {}
        query = data.get("query", "")
        article_url = data.get("url", "")
        headline = data.get("headline", "")

        if not article_url:
            return jsonify({"ok": False, "error": "Missing url"}), 400

        database.record_click(query, article_url, headline)
        return jsonify({"ok": True})

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"})


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)