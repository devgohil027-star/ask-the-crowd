"""
providers/search_provider.py

The default data source: finds real Reddit discussion threads using
the Tavily search API (https://tavily.com), restricted to reddit.com.

This works today without needing Reddit's own API access (which, as of
mid-2026, requires applying and waiting for approval). The trade-off:
results are ranked by search relevance, not by upvotes, since search
snippets don't carry Reddit's vote counts. See providers/reddit_provider.py
for the richer, upvote-ranked version once you have Reddit API access.
"""

import os
import re
from tavily import TavilyClient

SUBREDDIT_PATTERN = re.compile(r"reddit\.com/r/([^/]+)/")

# Snippets shorter than this rarely have enough substance to be useful.
MIN_TEXT_LENGTH = 30


def _get_client():
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing TAVILY_API_KEY. Copy .env.example to .env and add your "
            "free Tavily API key (see README.md 'Step 1')."
        )
    return TavilyClient(api_key=api_key)


def _extract_subreddit(url):
    match = SUBREDDIT_PATTERN.search(url)
    return match.group(1) if match else None


def find_opinions(query, max_results=8):
    """
    Search Reddit (via Tavily) for the query and return real discussion
    threads, most relevant first.

    Returns a list of dicts shaped like:
    {text, score, author, subreddit, post_title, url, source="search"}
    `score` and `author` are None here - search snippets don't carry
    Reddit's vote/author data the way the API does.
    """
    client = _get_client()

    try:
        response = client.search(
            query=query,
            search_depth="basic",
            include_domains=["reddit.com"],
            max_results=max_results,
        )
    except Exception as exc:  # Tavily raises its own exception types
        raise RuntimeError(f"Search API error: {exc}") from exc

    results = []
    seen_urls = set()

    for item in response.get("results", []):
        url = item.get("url", "")
        if not url or url in seen_urls:
            continue
        seen_urls.add(url)

        text = (item.get("content") or "").strip()
        if len(text) < MIN_TEXT_LENGTH:
            continue

        results.append({
            "text": text,
            "score": None,
            "author": None,
            "subreddit": _extract_subreddit(url),
            "post_title": item.get("title"),
            "url": url,
            "source": "search",
        })

    return results
