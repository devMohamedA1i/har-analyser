"""HAR archive analysis: waterfalls, slow domains, cache behaviour."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime
from urllib.parse import urlparse


def _header_value(headers, name):
    lowered = name.lower()
    for header in headers or []:
        if str(header.get("name", "")).lower() == lowered:
            return header.get("value", "")
    return ""


def _entry_domain(entry):
    url = (entry.get("request") or {}).get("url", "")
    return urlparse(url).hostname or ""


def _phase_total(entry):
    timings = entry.get("timings") or {}
    total = 0.0
    for value in timings.values():
        if isinstance(value, (int, float)) and value > 0:
            total += float(value)
    if total == 0:
        total = float(entry.get("time", 0) or 0)
    return round(total, 3)


def analyse_har(data):
    log = data.get("log", data) if isinstance(data, dict) else {}
    entries = log.get("entries", []) or []
    waterfall = []
    domains = defaultdict(lambda: {"requests": 0, "total_ms": 0.0, "bytes": 0})
    cache_hits = 0
    endpoints = []
    total_bytes = 0
    for entry in entries:
        request = entry.get("request") or {}
        response = entry.get("response") or {}
        content = response.get("content") or {}
        size = int(content.get("size", 0) or 0)
        total_bytes += size
        domain = _entry_domain(entry)
        duration = _phase_total(entry)
        domains[domain]["requests"] += 1
        domains[domain]["total_ms"] += duration
        domains[domain]["bytes"] += size
        if int(response.get("status", 0) or 0) == 304:
            cache_hits += 1
        cache_control = _header_value(response.get("headers"), "cache-control").lower()
        is_cacheable = "no-store" not in cache_control and "private" not in cache_control
        endpoints.append(
            {
                "url": request.get("url", ""),
                "method": request.get("method", ""),
                "status": response.get("status", 0),
                "duration_ms": duration,
                "started": entry.get("startedDateTime", ""),
                "size": size,
                "cacheable": is_cacheable,
                "from_cache": int(response.get("status", 0) or 0) == 304,
            }
        )
        waterfall.append(
            {
                "url": request.get("url", ""),
                "domain": domain,
                "method": request.get("method", ""),
                "started": entry.get("startedDateTime", ""),
                "start_ms": _start_offset(entry, entries),
                "duration_ms": duration,
                "timings": entry.get("timings") or {},
            }
        )
    slowest = sorted(endpoints, key=lambda e: -e["duration_ms"])
    slow_domains = [
        {
            "domain": name,
            "requests": v["requests"],
            "total_ms": round(v["total_ms"], 3),
            "bytes": v["bytes"],
        }
        for name, v in sorted(domains.items(), key=lambda kv: -kv[1]["total_ms"])
    ]
    return {
        "entries": len(entries),
        "total_bytes": total_bytes,
        "cache_hits": cache_hits,
        "cache_misses": len(entries) - cache_hits,
        "slowest": slowest,
        "slow_domains": slow_domains,
        "waterfall": waterfall,
    }


def _start_offset(entry, entries):
    def parse(value):
        try:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return None

    starts = [parse(e.get("startedDateTime", "")) for e in entries]
    starts = [s for s in starts if s is not None]
    mine = parse(entry.get("startedDateTime", ""))
    if mine is None or not starts:
        return 0.0
    return round((mine - min(starts)).total_seconds() * 1000, 3)


def top_slow(report, count=5):
    return report.get("slowest", [])[:count]


def load_har(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)
