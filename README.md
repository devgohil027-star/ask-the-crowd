# Ask the Crowd — Reddit Opinion Finder

A tiny app with one job: you type what you want suggestions on (e.g.
*"best noise-cancelling headphones"*), and it surfaces real Reddit
discussion threads — not ads, not SEO blogspam.

## Two data sources, one app

Reddit's own API currently requires applying for access and waiting
for approval (sometimes weeks, sometimes never, for personal projects
- this changed in late 2025/early 2026). So this app ships with two
interchangeable backends, controlled by one setting in `.env`:

| `DATA_SOURCE=` | What it does | Setup needed | Ranking |
|---|---|---|---|
| `search` (default) | Finds Reddit threads via the Tavily search API, restricted to reddit.com | Free Tavily key, works today | By search relevance |
| `reddit` | Pulls comments directly via Reddit's official Data API (PRAW) | Requires approved Reddit API access | By real upvotes |

Start with `search` so you have a working app today. Switch to `reddit`
later if/when your API access is approved — no code changes needed,
just flip the setting.

---

## Setup (step by step)

### Step 1: Get a free Tavily API key (2 minutes, works today)

1. Go to **https://app.tavily.com** and sign up (no credit card required).
2. Once logged in, your API key is shown on the dashboard - copy it.
3. That's it. Free tier includes 1,000 searches/month.

### Step 2: Install the project

```bash
git clone <your-repo-url>
cd reddit-opinion-finder

python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### Step 3: Add your credentials

```bash
cp .env.example .env
```

Open `.env` and paste in your Tavily key:

```
DATA_SOURCE=search
TAVILY_API_KEY=the_key_you_copied
```

`.env` is already in `.gitignore`, so your key won't get committed to GitHub.

### Step 4: Run it

```bash
python app.py
```

Open **http://localhost:5000**, type something like "best budget
mechanical keyboard", and hit **Ask Reddit**.

---

## Optional: AI-generated "key idea" summaries

Each result can show a one-line summary highlighting its key
recommendation, powered by **Groq's free API** (no credit card, ever -
this is a genuinely free tier, not a trial).

1. Go to **https://console.groq.com**, sign in, and create an API key.
2. In `.env`, set:
   ```
   GROQ_API_KEY=the_key_you_copied
   ```
3. Restart the app (`python app.py`).

That's it - no other code changes. This is entirely optional: if
`GROQ_API_KEY` is left blank, the app just shows results without the
summary line. A failed or rate-limited summary call never breaks the
main search - it's designed to fail quietly.

---

## Switching to the full Reddit API (later, optional)

When you want real upvote-ranked comments instead of search snippets:

1. **Request access.** Reddit now requires explicit approval before
   issuing API credentials. File a request here:
   https://support.reddithelp.com/hc/en-us/requests/new?ticket_form_id=14868593862164&tf_42139884615700=api_request_type_developer_clone
   Describe your project plainly (a personal tool that searches Reddit
   for product recommendations). Approval timelines vary and aren't
   guaranteed for personal projects right now.
2. **Once approved**, go to https://www.reddit.com/prefs/apps and
   create a "script" type app to get a client ID and secret.
3. In `.env`, set:
   ```
   DATA_SOURCE=reddit
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_client_secret
   REDDIT_USER_AGENT=opinion-finder-app/1.0 by u/your_reddit_username
   ```
4. Restart the app. No other changes needed — `app.py` automatically
   routes to `providers/reddit_provider.py` when `DATA_SOURCE=reddit`.

---

## Project structure

```
reddit-opinion-finder/
├── app.py                       # Flask app: serves the page + /api/search
├── summarizer.py                 # Optional: Groq-powered key-idea summaries
├── providers/
│   ├── search_provider.py        # Default: Tavily search, reddit.com only
│   └── reddit_provider.py        # Optional: official Reddit Data API (PRAW)
├── requirements.txt
├── .env.example
├── templates/
│   └── index.html                # The search page
└── static/
    ├── style.css
    └── script.js
```

## Notes

- In `search` mode, results are real Reddit page snippets ranked by
  relevance — not by upvotes, since search results don't carry vote
  counts. The UI reflects this honestly (no "Top voice" badge, no
  invented scores).
- In `reddit` mode, this only ever *reads* public Reddit data — no
  posting, no login on behalf of users.
- Comments under 40 characters or with fewer than 2 upvotes are
  filtered out automatically in `reddit` mode — these tend to be
  low-effort noise.

## License

MIT — do whatever you like with it.
