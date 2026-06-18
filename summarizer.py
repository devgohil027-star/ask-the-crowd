"""
summarizer.py

Optional layer: adds a one-line "key idea" summary to each result using
Groq's API (https://console.groq.com - free, no credit card needed).

This is intentionally fail-quiet. If GROQ_API_KEY isn't set, or the
call fails for any reason (rate limit, network, bad response), the app
just shows results without summaries instead of breaking the main
search feature - summaries are a bonus, not a dependency.
"""

import os
import json
import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = (
    "You summarize short excerpts from Reddit discussions. "
    "For each numbered excerpt given, write ONE short sentence (12 words "
    "or fewer) capturing the key recommendation or opinion it expresses. "
    "Respond with ONLY a JSON array of strings, in the same order, with "
    "exactly as many items as excerpts given. No other text, no markdown."
)


def summarize_batch(texts, timeout=15):
    """
    Takes a list of excerpt strings, returns a list of one-line summaries
    of the same length (using None for any that couldn't be summarized).
    """
    if not texts:
        return []

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return [None] * len(texts)

    numbered = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(texts))

    try:
        response = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": numbered},
                ],
                "temperature": 0.2,
                "max_tokens": 600,
            },
            timeout=timeout,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"].strip()

        # Models sometimes wrap JSON in markdown fences despite instructions.
        if content.startswith("```"):
            content = content.strip("`")
            if "\n" in content:
                content = content.split("\n", 1)[1]

        summaries = json.loads(content)

        if isinstance(summaries, list) and len(summaries) == len(texts):
            return [str(s).strip() if s else None for s in summaries]

    except Exception:
        pass  # Summaries are a bonus - fail quietly and move on.

    return [None] * len(texts)
