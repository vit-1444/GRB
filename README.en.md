# Global Response Benchmark

[Live leaderboard](https://vit-1444.github.io/GRB/) · [JSON](https://vit-1444.github.io/GRB/grb.json)

The pending Meta entry mentions DeepSeek without specifying R1. The association comes from TechCrunch's coverage. Its timestamp is estimated from the LinkedIn activity ID.

[中文](README.md) · [Deployment](DEPLOY.md)

GRB measures documented public responses by overseas AI companies following a Chinese model launch. It does not measure capability or establish causation from timing.

Use Python 3.11+ with the standard library. Run `python -m unittest -v`, then `python grb.py` and open site/index.html. SQLite is rebuilt from versioned JSON. Run `python collect.py` separately for RSS and Atom leads. Unreviewed leads never affect rankings.

Edit config.json for companies, feeds and rules. Add releases in data/models.json. Events in data/events.json require the original URL, excerpt, action and publication timestamps with offsets, vendor, model, category, evidence and status. Human approval requires reviewer and reviewed_at. Submit changes through a reviewed pull request.

Base points for staff mention, executive comment, technical analysis, targeted pricing, paid feature unlock, competing release and explicit R&D strategy change are 1, 2, 3, 5, 6, 8 and 10 respectively. Multiply by 1 through hour 24, 0.8 through 72 and 0.6 through 168, starting at release. Multiply again by 1 for explicit official acknowledgement, 0.7 for direct evidence, 0.3 for indirect evidence or zero for timing alone. Sum the best eligible approved score per vendor and divide by the full panel size times maximum base, then multiply by 100. Partial coverage gives a lower bound. No eligible evidence means unknown.

The initial DeepSeek-R1 audit uses the official launch post as time zero. The [Altman comment reported by Axios](https://www.axios.com/2025/01/28/altman-deepseek-r1-ai-models-openai) fell around hour 182. It remains pending and outside the window. See the Chinese README for timestamp derivation and corroboration.

Create new versioned rules files for changes. Builds replay all history snapshots and fail on divergence. Commit snapshots and code together. Downloads reflect the latest build. MIT applies to code, third-party excerpts retain their original rights.
