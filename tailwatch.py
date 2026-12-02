"""TailWatch: auditable Solana pool observations. Python 3.10+, no dependencies."""
import argparse
import datetime as dt
import hashlib
import html
import json
import math
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

API = 'https://api.coingecko.com/api/v3/onchain'


def number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def fetch(path):
    key = os.environ.get('COINGECKO_API_KEY', '')
    pro = os.environ.get('COINGECKO_PLAN', 'demo') == 'pro'
    base = 'https://pro-api.coingecko.com/api/v3/onchain' if pro else API
    headers = {'accept': 'application/json', 'User-Agent': 'TailWatch/0.1'}
    if key:
        headers['x-cg-pro-api-key' if pro else 'x-cg-demo-api-key'] = key
    url = base + path
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
            data = json.load(response)
    except urllib.error.HTTPError as exc:
        raise ValueError(f'CoinGecko HTTP {exc.code}; check plan/key or wait for rate limit reset.') from None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ValueError(f'Data unavailable: {type(exc).__name__}; no report generated.') from None
    if not isinstance(data, dict) or not isinstance(data.get('data'), list):
        raise ValueError('Unexpected pool response; no report generated.')
    return url, data


def capture(previous=None):
    url, data = fetch('/networks/solana/trending_pools')
    pools = {p['id']: p for p in data['data']}
    sources = [url]
    # Revisit previously seen pools even after they leave the trending list.
    # Absence from trending is not evidence that a pool has failed.
    old = previous.get('response', {}).get('data', []) if previous else []
    missing = [p['attributes']['address'] for p in old if p['id'] not in pools]
    if len(missing) > 100:
        raise ValueError('Baseline exceeds 100 missing pools; split the watchlist.')
    for offset in range(0, len(missing), 20):
        path = '/networks/solana/pools/multi/' + ','.join(urllib.parse.quote(a, safe='') for a in missing[offset:offset + 20])
        source, more = fetch(path)
        sources.append(source)
        pools.update({p['id']: p for p in more['data']})
    response = {'data': list(pools.values())}
    encoded = json.dumps(response, sort_keys=True).encode()
    return {'captured_at': dt.datetime.now(dt.timezone.utc).isoformat(),
            'network': 'solana', 'sources': sources,
            'sha256': hashlib.sha256(encoded).hexdigest(), 'response': response}


def analyze(snapshot, previous=None):
    baseline = {p['id']: p for p in previous['response']['data']} if previous else {}
    rows = []
    for pool in snapshot['response']['data']:
        a = pool['attributes']
        liq = number(a.get('reserve_in_usd'))
        vol = number(a.get('volume_usd', {}).get('h24'))
        price = number(a.get('price_change_percentage', {}).get('h24'))
        prior = baseline.get(pool['id'], {}).get('attributes', {})
        old_liq = number(prior.get('reserve_in_usd'))
        delta = (liq / old_liq - 1) * 100 if liq is not None and old_liq is not None and old_liq > 0 else None
        ratio = vol / liq if vol is not None and liq is not None and liq > 0 else None
        flags = []
        if liq is None:
            flags.append('Liquidity unavailable')
        elif liq < 50000:
            flags.append('Liquidity below $50,000')
        if delta is not None and delta <= -25:
            flags.append('Liquidity fell at least 25% since baseline')
        if ratio is not None and ratio >= 10:
            flags.append('24h volume / current liquidity at least 10x')
        if price is not None and abs(price) >= 30:
            flags.append('Absolute 24h price move at least 30%')
        rows.append({'id': pool['id'], 'address': a['address'], 'name': a.get('name', pool['id']),
                     'liquidity_usd': liq, 'volume_24h_usd': vol, 'price_change_24h_pct': price,
                     'volume_liquidity_ratio': ratio, 'liquidity_change_pct': delta, 'flags': flags})
    rows.sort(key=lambda row: (-len(row['flags']), row['id']))
    missing = sorted(set(baseline) - {r['id'] for r in rows})
    return {'captured_at': snapshot['captured_at'],
            'baseline_at': previous['captured_at'] if previous else None,
            'sources': snapshot['sources'], 'sha256': snapshot['sha256'],
            'rows': rows, 'unavailable_pool_ids': missing}


def fmt(value, suffix='', currency=False):
    if value is None:
        return 'Unavailable'
    return ('$' if currency else '') + f'{value:,.2f}' + suffix


def render(report):
    esc = html.escape
    cards = []
    for row in report['rows']:
        link = 'https://www.geckoterminal.com/solana/pools/' + urllib.parse.quote(row['address'], safe='')
        flags = ''.join('<li>' + esc(flag) + '</li>' for flag in row['flags']) or '<li>No configured threshold crossed. Safety not assessed.</li>'
        metrics = [('Liquidity', fmt(row['liquidity_usd'], currency=True)),
                   ('24h volume', fmt(row['volume_24h_usd'], currency=True)),
                   ('24h price change', fmt(row['price_change_24h_pct'], '%')),
                   ('Volume / liquidity', fmt(row['volume_liquidity_ratio'], 'x')),
                   ('Liquidity vs baseline', fmt(row['liquidity_change_pct'], '%'))]
        cells = ''.join('<div><small>' + label + '</small><strong>' + esc(value) + '</strong></div>' for label, value in metrics)
        cards.append('<article><h2><a href="' + link + '">' + esc(row['name']) + '</a></h2><code>' + esc(row['address']) + '</code><div class="metrics">' + cells + '</div><ul>' + flags + '</ul></article>')
    links = ''.join('<li><a href="' + esc(url, quote=True) + '">' + esc(url) + '</a></li>' for url in report['sources'])
    baseline = esc(report['baseline_at'] or 'None. First observation; no historical liquidity comparison yet.')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TailWatch | Solana liquidity field notes</title><style>
body{font:16px/1.55 system-ui;background:#101a23;color:#e8f1f5;max-width:1120px;margin:auto;padding:32px}h1{font-size:48px;margin:8px 0}h2{font-size:23px}a{color:#82e7c7}small{display:block;color:#aabecb}strong{display:block;font-size:20px}.metrics{display:flex;flex-wrap:wrap;gap:25px;margin:20px 0}article{background:#192a36;border:1px solid #38505e;border-radius:14px;padding:24px;margin:20px 0}code{overflow-wrap:anywhere;font-size:12px}li{margin:5px 0}.note{border-left:4px solid #eab76b;padding:10px 18px;background:#252b30}footer{font-size:13px;color:#abc0cb;overflow-wrap:anywhere}summary{cursor:pointer}
</style><header><small>SOLANA / OBSERVATIONS WITH RECEIPTS</small><h1>TailWatch</h1><p>Follow liquidity, not just the trending list.</p></header>''' + '<p>Captured (UTC): ' + esc(report['captured_at']) + '<br>Baseline (UTC): ' + baseline + '</p><div class="note">Read-only market observations. Threshold flags are prompts for investigation, not fraud findings, safety ratings or trade recommendations. No wallet connection or transactions.</div><p>' + str(len(report['rows'])) + ' pools observed; ' + str(sum(bool(r['flags']) for r in report['rows'])) + ' crossed a configured threshold. This is a trending sample, not the entire Solana market.</p>' + ''.join(cards) + '<details><summary>Method, evidence and limitations</summary><p>Thresholds: liquidity &lt; $50k; decline since baseline &le; -25%; 24h volume / current liquidity &ge; 10x; absolute 24h price change &ge; 30%. Thresholds are heuristic, not calibrated predictions. Liquidity is a pool reserve value, not executable depth. Volume and liquidity use different time windows. USD liquidity changes can result from price moves as well as deposits/withdrawals. Missing values are never treated as zero. Returning pools are fetched by address when no longer trending.</p><p>Unavailable baseline pool IDs: ' + esc(', '.join(report['unavailable_pool_ids']) or 'None') + '</p><p>Normalized response SHA-256: <code>' + esc(report['sha256']) + '</code></p></details><footer><p>Data provided by <a href="https://www.coingecko.com/en/api">CoinGecko</a>. Raw observations and machine-readable report accompany this page. Capture time is retrieval time; upstream data may be cached.</p><ul>' + links + '</ul></footer></html>'


def load(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if value.get('network') != 'solana':
        raise ValueError('Expected Solana snapshot.')
    expected = hashlib.sha256(json.dumps(value['response'], sort_keys=True).encode()).hexdigest()
    if value.get('sha256') != expected:
        raise ValueError('Snapshot checksum mismatch.')
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--previous', help='Earlier snapshot.json; revisits pools that left trending')
    parser.add_argument('--snapshot', help='Replay an existing verified snapshot without networking')
    parser.add_argument('--out', default='run', help='New output directory; existing evidence is never overwritten')
    args = parser.parse_args()
    try:
        out = Path(args.out)
        if out.exists():
            raise ValueError('Output directory exists; choose a new directory to preserve evidence.')
        previous = load(args.previous) if args.previous else None
        snapshot = load(args.snapshot) if args.snapshot else capture(previous)
        if previous and dt.datetime.fromisoformat(snapshot['captured_at']) <= dt.datetime.fromisoformat(previous['captured_at']):
            raise ValueError('Current capture must be later than baseline.')
        report = analyze(snapshot, previous)
        out.mkdir(parents=True)
        (out / 'snapshot.json').write_text(json.dumps(snapshot, indent=2), encoding='utf-8')
        (out / 'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        (out / 'report.html').write_text(render(report), encoding='utf-8')
        print(f'Observed {len(report["rows"])} pools. Saved evidence and report: {out.resolve()}')
    except (ValueError, KeyError, OSError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
