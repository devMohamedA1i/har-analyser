# net-har-analyser

Parses browser `.har` archives to report waterfalls, slowest domains, cache hits/misses, and transfer sizes. Written in Python for networking, protocols, proxies, and parsers, it runs locally and its test suite is fully testable offline.

## Problem

HAR files are the ground truth for web performance debugging. This analyser turns them into ranked slow endpoints, per-domain totals, and waterfall timing offsets.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Analyse a HAR file:

```bash
net-har-analyser trace.har --format json
```

3. Top 10 slowest:

```bash
net-har-analyser trace.har --top 10
```

## Architecture

Each entry's duration sums positive HAR timings (blocked/dns/connect/ssl/send/wait/receive), falling back to total `time`. Cache hits are 304 responses; cacheability follows `Cache-Control: no-store/private`. Waterfall offsets are relative to the earliest entry.

## Usage

```python
from net_har_analyser import analyse_har

report = analyse_har(har_data)
print(report["slowest"][0])
```

CLI flags: positional `har` (or `-`), `--top`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
