const form = document.getElementById("search-form");
const input = document.getElementById("query");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");

function escapeHTML(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function setStatus(message, isError = false) {
  if (!message) {
    statusEl.hidden = true;
    statusEl.textContent = "";
    return;
  }
  statusEl.hidden = false;
  statusEl.textContent = message;
  statusEl.classList.toggle("status--error", isError);
}

function renderResults(results, source) {
  resultsEl.innerHTML = "";
  results.forEach((r, i) => {
    const card = document.createElement("article");
    card.className = "card";
    card.style.animationDelay = `${i * 60}ms`;

    // Only the upvote-ranked Reddit-API mode can honestly claim a "top" pick.
    if (i === 0 && source === "reddit") {
      const badge = document.createElement("span");
      badge.className = "badge";
      badge.textContent = "Top voice";
      card.appendChild(badge);
    }

    const rail = document.createElement("div");
    rail.className = "score-rail";
    if (typeof r.score === "number") {
      rail.innerHTML = `<span class="arrow">▲</span><span class="score">${r.score}</span>`;
    } else {
      rail.innerHTML = `<span class="arrow">🔎</span>`;
    }
    card.appendChild(rail);

    const metaParts = [];
    if (r.subreddit) {
      metaParts.push(`<span class="subreddit">r/${escapeHTML(r.subreddit)}</span>`);
    }
    if (r.author) {
      metaParts.push(`<span class="author">u/${escapeHTML(r.author)}</span>`);
    }
    const linkLabel = r.post_title ? `on: ${escapeHTML(r.post_title)}` : "view thread";
    metaParts.push(
      `<a class="source" href="${r.url}" target="_blank" rel="noopener noreferrer">${linkLabel}</a>`
    );

    const body = document.createElement("div");
    body.className = "card-body";
    const keyIdeaHtml = r.summary
      ? `<p class="key-idea">💡 ${escapeHTML(r.summary)}</p>`
      : "";
    body.innerHTML = `
      ${keyIdeaHtml}
      <p class="comment">${escapeHTML(r.text)}</p>
      <div class="meta">${metaParts.join('<span class="dot">·</span>')}</div>
    `;
    card.appendChild(body);
    resultsEl.appendChild(card);
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const q = input.value.trim();
  if (!q) return;

  resultsEl.innerHTML = "";
  setStatus("Searching Reddit threads…");

  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);

    // Show a second-phase hint while the response is being parsed
    // (Groq summary call happens server-side before the response is sent)
    setStatus("Reading threads & generating key ideas…");

    const data = await res.json();

    if (!res.ok) {
      setStatus(data.error || "Something went wrong.", true);
      return;
    }

    if (!data.results || data.results.length === 0) {
      setStatus(data.message || "No results found. Try a different phrasing.");
      return;
    }

    setStatus(null);
    renderResults(data.results, data.source);
  } catch (err) {
    setStatus("Couldn't reach the server. Is it running?", true);
  }
});
