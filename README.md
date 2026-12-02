# TailWatch

Auditable Solana liquidity field notes for researchers and writers. Built on 2 December 2026 with Codex assistance, targeting the Long Tail Analytics, Data & Media track.

## Current status

Working local prototype, not a submitted or accepted contest entry. The first live CoinGecko request succeeded and offline replay works. An unauthenticated request returned HTTP 401; after obtaining complimentary Analyst access, an authenticated comparison succeeded. No prize has been earned. Superteam profile, API access, an authenticated live comparison and the unlisted demo video are complete. Final contest submission remains outstanding. The animations below replay captured program output and saved data; they are not browser screenshots or a continuous screen recording.

## Run

Python 3.10+; no third-party packages, wallet, funds or signing needed.

```powershell
python tailwatch.py --out first-run
python tailwatch.py --previous first-run/snapshot.json --out later-run
python tailwatch.py --snapshot sample-snapshot.json --out offline-replay
python -m unittest -v
```

Open the generated `report.html` in your browser. Every run also saves `snapshot.json` and `report.json`. Output folders must be new so earlier evidence cannot be accidentally overwritten. Comparisons use the exact baseline timestamp; the tool does not label an arbitrary interval as a 24-hour change.

Optional credentials: copy the variable names in `.env.example` into your shell environment. The script does not automatically load `.env` files. `COINGECKO_PLAN=pro` selects the pro endpoint for an Analyst/paid key. Keys are sent in headers, never saved in report files. Do not publish keys or account details. Public access without a key worked in the recorded test but is not guaranteed; rate limits and endpoint availability can change.

## How CoinGecko API is used

`GET /onchain/networks/solana/trending_pools` obtains a discovery sample. With a baseline, previously seen pools that leave trending are revisited via `GET /onchain/networks/solana/pools/multi/{addresses}`. This prevents the common mistake of treating departure from trending as failure. Provider URLs, retrieval time, normalized raw responses and their SHA-256 are saved so each number can be traced and replayed. SHA-256 detects changes to saved content; it is not proof signed by the provider.

The program uses reserve value, 24-hour volume and provider-supplied price changes to produce explicit, deterministic observations. No LLM invents explanations. The report attributes data to [CoinGecko](https://www.coingecko.com/en/api).

## How Solana is used

Only Solana onchain pool data is requested. Pool addresses link to their GeckoTerminal pages. Integration is read-only; no deployed program, wallet connection, transfers or trading.

## Method and limitations

Flags trigger at liquidity below $50,000; liquidity decrease of at least 25% against baseline; 24h volume divided by current liquidity at least 10; or absolute 24h price move at least 30%. These are arbitrary investigation thresholds, not empirically calibrated fraud or investment predictions. No flags does not mean safe.

The discovery sample is biased toward trending pools, not a complete market census. A pool's USD reserve is not executable market depth, and changing token prices can change reserve value without withdrawals. Current reserve and 24h volume have different time windows. Missing and non-finite numbers remain unknown; missing pools are explicitly listed. Capture time is retrieval time, and provider caching may delay observations. At most 100 baseline pools outside trending can be revisited per run. No background process or daily schedule is installed.

## Verification

Five unit tests cover missing values, zero reserves, threshold boundaries, disappeared pools and HTML escaping of untrusted token names. `sample-snapshot.json`, `sample-report.json` and `sample-report.html` contain the first real API observation and generated output. Short-interval comparisons do not demonstrate long-term predictive value.

## Submission preparation

Source: [official track](https://superteam.fun/earn/listing/long-tail-analytics-data-and-media-with-coingecko-data/), [event](https://superteam.fun/earn/hackathon/long-tail/). Check the live deadline and terms again before submitting. Required public material includes a working build/repository, a public GitHub repository, a demo video up to three minutes, setup instructions, API and Solana explanations and 2–4 screenshots/GIFs. Submission materials are still being prepared.

AI disclosure: Codex researched the opportunity, designed and wrote this prototype and tests. Do not claim the human operator personally authored all code. Only the actual entrant may confirm their identity, eligibility, rights and acceptance of terms.



## Recorded output demo

![Actual CLI output replay](replay-demo.gif)

![Saved evidence and tests](evidence-demo.gif)

See DEMO_NOTES.txt and recorded-output.json for provenance. The demo is 72 seconds and contains no voiceover. It was recorded before the authenticated comparison and correctly labels that test as pending at recording time. The later result is documented below.


## Authenticated live verification

On 2 December 2026 at 16:34 UTC, the prototype used two CoinGecko API requests to obtain 21 pools and compare all 20 baseline pools. No baseline pool was unavailable. The second request revisited a pool outside the current trending list. See verified-snapshot.json, verified-report.json and verified-report.html. The key was supplied through a process environment variable and is absent from all published files.

[Unlisted prototype demo on YouTube](https://youtu.be/AF5c97oEQlQ). The video replays genuine output captured before this later authenticated run; its pending-test caption is historical, not the current status.

