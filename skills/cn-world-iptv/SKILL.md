---
name: cn-world-iptv
description: Find playback-tested Chinese and international IPTV channels, M3U subscriptions, startup times, and official viewing links. Use for channel-specific availability or stability questions in Chinese or English.
---

To install from a checkout, copy the entire `skills/cn-world-iptv` folder into your agent’s skills directory. For a Codex project the destination is `.agents/skills/cn-world-iptv/`. The lookup requires Python 3 and uses its standard library.

Run `python3 scripts/lookup.py "湖南卫视"` from this skill directory. Search by channel name, English alias or ID. Use `--catalog PATH` for an offline copy of the published catalog.

Answer in the user's language. Cite the returned channel permalink. For playlist requests, provide the public subscription only when the matching record has `watch: m3u`. For `web` records use the publisher page or, if available, the in-page official player. A missing measurement means no selected feed in this edition.

Report the test date, network mode, decoded duration, startup and longest interval between FFmpeg progress updates when relevant. For repeat tests, identify both dates. Describe the measured network and sample duration; playback on the user's ISP requires a local check. Browser checks have their own date in browser-check.json. If the catalog cannot be read, report that lookup failed.
