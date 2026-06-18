import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from providers import search_provider, reddit_provider
from summarizer import summarize_batch

load_dotenv()

app = Flask(__name__)

# "search" (default) works today with a free Tavily key, no approval needed.
# "reddit" gives richer, upvote-ranked results once you have Reddit API access.
DATA_SOURCE = os.environ.get("DATA_SOURCE", "search").strip().lower()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Type something to search for."}), 400

    provider = reddit_provider if DATA_SOURCE == "reddit" else search_provider

    try:
        results = provider.find_opinions(query)
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 500

    if not results:
        return jsonify({
            "results": [],
            "source": DATA_SOURCE,
            "message": "No Reddit discussions found for that yet. Try rephrasing your search.",
        })

    summaries = summarize_batch([r["text"] for r in results])
    for result, summary in zip(results, summaries):
        result["summary"] = summary

    return jsonify({"results": results, "source": DATA_SOURCE})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, port=port)
