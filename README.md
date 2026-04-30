# reddit-newsletter

Reddit-aggregator daily newsletter engine. Watches 5-50 subreddits in
your niche; Qwen summarizes top posts; ships a daily digest.

Different from `newsletter-engine` (which aggregates RSS) — this is
specifically Reddit-driven, which is the highest-leverage channel for
some niches (smb, indie devs, parenting, gear, etc).

## Pricing

- DIY: $0 (operator-as-owner; sponsorship monetization)
- DFY: $1,499/mo per niche (we operate)

## Niches that print on Reddit-aggregation

- Small-business tactical (r/smallbusiness, r/Entrepreneur, r/HVAC)
- Indie hacker / startup (r/IndieHackers, r/SaaS)
- Parenting (r/Parenting, r/Mommit, r/daddit)
- Outdoor gear (r/CampingGear, r/Ultralight)
- Personal finance (r/personalfinance, r/leanfire)
- Beer / food / cocktails (r/beer, r/AskCulinary)

## Run

```powershell
cd C:\openclaw-products\reddit-newsletter
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

# Ollama running locally
redditdigest build --config examples/smb-niche.yaml --out issues/2026-04-29.md
```

## Roadmap
- [ ] OAuth-authed reads (higher rate limit)
- [ ] Comment-thread summarization (top 3 comment takes per post)
- [ ] Beehiiv / Substack publish API
- [ ] Per-niche prompt tuning
- [ ] Sponsorship slot insertion
