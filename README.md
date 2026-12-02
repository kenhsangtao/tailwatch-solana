# TailWatch

Auditable Solana liquidity field notes for researchers and writers. Built on 2 December 2026 for the Long Tail Analytics, Data & Media track.

## Current status

Working prototype; final contest submission is pending. Five unit tests pass. After an unauthenticated request returned HTTP 401, complimentary Analyst access enabled a successful authenticated comparison at 16:34 UTC on 2 December: two API requests, 21 pools observed, all 20 baseline pools compared, no baseline pool unavailable. One prior pool was revisited outside the current trending list. No prize or contest acceptance is claimed.

[72-second unlisted demo](https://youtu.be/AF5c97oEQlQ). It replays genuine executable output and a saved API observation, rather than a continuous desktop recording. Its pending-test caption reflects the earlier recording time; the later authenticated result is described above.

## Run

Python 3.10+; no third-party packages.

```powershell
python tailwatch.py --out first-run
python tailwatch.py --previous first-run/snapshot.json --out later-run
python tailwatch.py --snapshot sample-snapshot.json --out offline-replay
python -m unittest -v
```

Set COINGECKO_API_KEY in the process environment and COINGECKO_PLAN=pro for Analyst access. Variable names are documented in .env.example; the script does not load .env automatically. Keys belong in headers, never public files. Open the generated report.html; snapshot.json and report.json preserve evidence. Use a new output folder for each run.

## How CoinGecko API is used

CoinGecko onchain REST data drives discovery, reserve values, 24h volume, price changes and explicit threshold flags. The Solana trending_pools endpoint discovers a sample. A baseline triggers pools/multi requests for previously observed pools outside trending, so disappearance from a list is not mistaken for liquidity failure. Source URLs, retrieval times, normalized raw responses and SHA-256 checksums support offline replay. Checksums detect file changes; they are not provider signatures. Data provided by [CoinGecko](https://www.coingecko.com/en/api).

## How Solana is used

Only Solana pool data is requested. Addresses link to GeckoTerminal. The integration is read-only: no wallets, signing, trading or fund transfers.

## Method and limits

Flags trigger at reserve below $50,000, reserve decline of at least 25% against the exact baseline time, 24h volume/current reserve of at least 10x, or absolute 24h price move of at least 30%. These are investigation heuristics, not calibrated fraud predictions, safety ratings or trading recommendations. Trending is a biased sample, not a market census. USD reserves are not executable depth and can move with token prices. Volume and reserve use different time windows. Missing values stay unknown. Provider caching can delay observations. At most 100 baseline pools outside trending are revisited per run. Long-term predictive value is unvalidated.

## Tests and evidence

Tests cover missing values, zero reserves, non-finite numbers, the decline threshold boundary, unavailable pools and HTML escaping. sample-snapshot.json, sample-report.json and sample-report.html preserve the first real observation. The verified-* files document the later authenticated comparison when available.

## AI disclosure

Codex assisted opportunity research, design, implementation, tests and demo production. The human operator owns the account and decides whether to submit. No claim is made that the operator personally authored every line. The project uses Python standard libraries and CoinGecko data, not a reskinned starter kit.

## Demo animations

The following GIFs are labelled replays of captured program output and saved evidence. They are not browser screenshots.

<img width="1280" height="720" alt="evidence-demo" src="https://github.com/user-attachments/assets/079d5fc8-2fc7-4dbd-92b8-c7f6bc0f9a32" />
<img width="1280" height="720" alt="replay-demo" src="https://github.com/user-attachments/assets/e697ee2c-9657-4c54-91e5-1da0077ca9bb" />

## Authenticated evidence archive


The attached archive contains the complete raw snapshot and generated JSON/HTML report from the successful 16:34 UTC authenticated comparison. No API key is included.
[verified-comparison.zip](https://github.com/user-attachments/files/35753896/verified-comparison.zip)
