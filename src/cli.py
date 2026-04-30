"""reddit-newsletter CLI."""

from __future__ import annotations

from pathlib import Path

import click
import yaml

from .compose import render_issue, summarize_post
from .fetch import fetch_many


@click.group()
def cli() -> None:
    """Reddit-aggregator daily newsletter."""


@cli.command()
@click.option("--config", type=click.Path(exists=True, path_type=Path), required=True,
               help="YAML: name, niche, subreddits, time_window, limit_per_sub")
@click.option("--out", type=click.Path(path_type=Path), required=True)
def build(config: Path, out: Path) -> None:
    cfg = yaml.safe_load(config.read_text(encoding="utf-8"))
    posts = fetch_many(
        cfg["subreddits"],
        time_window=cfg.get("time_window", "day"),
        limit_per_sub=cfg.get("limit_per_sub", 10),
    )
    posts.sort(key=lambda p: p.score, reverse=True)
    posts = posts[:cfg.get("max_items_per_issue", 12)]

    summarized = []
    for p in posts:
        try:
            s = summarize_post(post=p, niche=cfg["niche"])
        except Exception:
            continue
        summarized.append((p, s))

    issue = render_issue(niche=cfg["niche"], posts=summarized,
                          publication_name=cfg.get("name", "Daily Reddit Digest"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(issue, encoding="utf-8")
    click.echo(f"wrote {out}  ({len(summarized)} items)")


if __name__ == "__main__":
    cli()
