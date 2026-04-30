"""Compose the daily digest from a batch of Reddit posts."""

from __future__ import annotations

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from .fetch import RedditPost

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def summarize_post(*, post: RedditPost, niche: str, client: OpenAI | None = None) -> str:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="local")
    user = f"""Subreddit: r/{post.subreddit}
Title: {post.title}
Score: {post.score}, Comments: {post.num_comments}

Body:
{post.selftext_excerpt}"""
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system",
             "content": f"You write 2-sentence summaries of Reddit posts for a daily digest "
                         f"newsletter. Niche: {niche}. Skip irrelevant posts (different topic). "
                         f"If irrelevant, output 'SKIP'."},
            {"role": "user", "content": user},
        ],
        max_tokens=200, temperature=0.3,
    )
    return (resp.choices[0].message.content or "").strip()


def render_issue(*, niche: str, posts: list[tuple[RedditPost, str]],
                  publication_name: str = "Daily Reddit Digest") -> str:
    lines = [f"# {publication_name} — {niche}", "", "Top from your watched subreddits:\n"]
    for post, summary in posts:
        if summary.upper().startswith("SKIP"):
            continue
        lines.append(f"## [{post.title}]({post.url})")
        lines.append(f"r/{post.subreddit} · {post.score} pts · {post.num_comments} comments\n")
        lines.append(summary + "\n")
    lines.append("\n---")
    lines.append("\n_You're getting this because you subscribed to {publication_name}._")
    return "\n".join(lines).format(publication_name=publication_name)
