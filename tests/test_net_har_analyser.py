import json

from net_har_analyser import analyse_har
from net_har_analyser.cli import main

HAR = {
    "log": {
        "entries": [
            {
                "startedDateTime": "2026-01-01T00:00:00Z",
                "time": 120,
                "request": {"method": "GET", "url": "https://cdn.example.com/a.js"},
                "response": {
                    "status": 200,
                    "headers": [{"name": "Cache-Control", "value": "max-age=3600"}],
                    "content": {"mimeType": "text/javascript", "size": 5000},
                },
                "timings": {
                    "blocked": 0,
                    "dns": 5,
                    "connect": 10,
                    "send": 1,
                    "wait": 100,
                    "receive": 4,
                },
            },
            {
                "startedDateTime": "2026-01-01T00:00:01Z",
                "time": 40,
                "request": {"method": "GET", "url": "https://api.example.com/data"},
                "response": {"status": 304, "headers": [], "content": {"size": 0}},
                "timings": {"wait": 40},
            },
        ]
    }
}


def test_analysis():
    report = analyse_har(HAR)
    assert report["entries"] == 2
    assert report["total_bytes"] == 5000
    assert report["cache_hits"] == 1
    assert report["slowest"][0]["url"].endswith("a.js")
    assert report["waterfall"][1]["start_ms"] == 1000
    assert report["slow_domains"][0]["domain"] == "cdn.example.com"


def test_cli(tmp_path, capsys):
    har = tmp_path / "trace.har"
    har.write_text(json.dumps(HAR))
    assert main([str(har), "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["entries"] == 2
