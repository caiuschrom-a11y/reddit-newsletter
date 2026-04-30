"""Pull top posts from a list of subreddits over a time window.

Uses Reddit's public .json endpoint — no auth required for public reads.
Rate limit ~60 req/min from a single IP; respect it with sleeps.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

USER_AGENT = "reddit-newsletter/0.1 (research)"


@dataclass
class RedditPost:
    subreddit: str
    title: str
    url: str
    author: str
    score: int
    num_comments: int
    posted_at: datetime
    selftext_excerpt: str    # first 1000 chars


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def fetch_top(subreddit: str, *, time_window: str = "day", limit: int = 25) -> list[RedditPost]:
    url = f"https://www.reddit.com/r/{subreddit}/top.json"
    params = {"t": time_window, "limit": limit}
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20.0) as c:
        r = c.get(url, params=params)
        r.raise_for_status()
        data = r.json()

    posts = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        posts.append(RedditPost(
            subreddit=d.get("subreddit", subreddit),
            title=d.get("title", ""),
            url=f"https://www.reddit.com{d.get('permalink', '')}",
            author=d.get("author", ""),
            score=int(d.get("score", 0)),
            num_comments=int(d.get("num_comments", 0)),
            posted_at=datetime.fromtimestamp(d.get("created_utc", 0), tz=timezone.utc),
            selftext_excerpt=(d.get("selftext", "") or "")[:1000],
        ))
    return posts


def fetch_many(subreddits: list[str], *, time_window: str = "day", limit_per_sub: int = 10,
               sleep_s: float = 1.5) -> list[RedditPost]:
    out: list[RedditPost] = []
    for sub in subreddits:
        try:
            out.extend(fetch_top(sub, time_window=time_window, limit=limit_per_sub))
        except httpx.HTTPError:
            continue
        time.sleep(sleep_s)
    return out
