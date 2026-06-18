"""
providers/reddit_provider.py

The richer data source: pulls real, upvote-ranked human comments
directly from Reddit via the official Data API (using PRAW).

Requires Reddit API credentials. As of mid-2026, Reddit requires you to
request and be granted access before these will work - see README.md
"Switching to the full Reddit API" for how to apply. Until you have
access, the app defaults to search_provider.py instead.
"""

import os
import re
import praw
from praw.exceptions import PRAWException

# Comments shorter than this are usually low-effort ("this", "+1", etc.)
# and rarely useful as an actual recommendation.
MIN_COMMENT_LENGTH = 40

# Skip bot/automod noise - we only want human opinions.
IGNORED_AUTHORS = {"AutoModerator", None}


def _get_reddit_client():
    client_id = os.environ.get("REDDIT_CLIENT_ID")
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
    user_agent = os.environ.get("REDDIT_USER_AGENT", "opinion-finder-app/1.0")

    if not client_id or not client_secret:
        raise RuntimeError(
            "Missing REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET. "
            "Set DATA_SOURCE=search in .env until you have Reddit API access "
            "(see README.md 'Switching to the full Reddit API')."
        )

    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )
    reddit.read_only = True
    return reddit


def _clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


def _is_usable_comment(comment):
    if comment.author is None or str(comment.author) in IGNORED_AUTHORS:
        return False
    if comment.body in ("[deleted]", "[removed]"):
        return False
    if len(comment.body) < MIN_COMMENT_LENGTH:
        return False
    if comment.score < 2:
        return False
    return True


def find_opinions(query, post_limit=15, comments_per_post=6, top_n=6):
    """
    Search Reddit for the query, pull well-upvoted human comments from
    the most relevant posts, and return the best ones, ranked by score.

    Returns a list of dicts shaped like:
    {text, score, author, subreddit, post_title, url, source="reddit"}
    """
    reddit = _get_reddit_client()
    candidates = []

    try:
        submissions = reddit.subreddit("all").search(
            query, sort="relevance", time_filter="year", limit=post_limit
        )

        for submission in submissions:
            if submission.over_18:
                continue

            submission.comment_sort = "top"
            submission.comments.replace_more(limit=0)  # skip "load more" pages

            count = 0
            for comment in submission.comments:
                if count >= comments_per_post:
                    break
                if not hasattr(comment, "body") or not _is_usable_comment(comment):
                    continue

                candidates.append({
                    "text": _clean_text(comment.body),
                    "score": comment.score,
                    "author": str(comment.author),
                    "subreddit": str(submission.subreddit),
                    "post_title": submission.title,
                    "url": f"https://reddit.com{comment.permalink}",
                    "source": "reddit",
                })
                count += 1

    except PRAWException as exc:
        raise RuntimeError(f"Reddit API error: {exc}") from exc

    # Rank by how upvoted the comment itself is.
    candidates.sort(key=lambda c: c["score"], reverse=True)

    # De-duplicate near-identical comments (repeated answers / copypasta)
    seen, deduped = set(), []
    for c in candidates:
        key = c["text"][:80].lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(c)

    return deduped[:top_n]
