# caia-metrics

> **Alpha — API stability not yet guaranteed.** External contributions welcome after v1.0.0. Until then this repo is developed in the open by the CAIA team only. See [CONTRIBUTING.md](CONTRIBUTING.md).

[![CI](https://github.com/prakashgbid/caia-metrics/actions/workflows/ci.yml/badge.svg)](https://github.com/prakashgbid/caia-metrics/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

**Install** (PyPI publish pending; install from tag):

```bash
pip install "caia-metrics @ git+https://github.com/prakashgbid/caia-metrics@v0.1.0"
```

Thin factory that wraps `prometheus_client` and enforces CAIA-standard metric
naming (`caia_<service>_<metric>`). Extracted from 6 CAIA services' hand-rolled
`metrics.py` modules, which each repeated the same ~5-line metric-declaration
boilerplate — this package reduces that to a single, uniform surface.

## Install

Workspace member of the `caia-platform` uv workspace
(`python/caia-metrics`, picked up automatically by the root
`[tool.uv.workspace] members = ["python/*"]`). From another package in the
monorepo:

```bash
uv add caia-metrics --editable ../caia-metrics
```

Or, for services outside the uv workspace (e.g. apps/ with a plain
`requirements.txt`):

```
caia-metrics @ git+file:///home/s903/caia-platform@main#subdirectory=python/caia-metrics
```

## Usage

```python
from caia_metrics import MetricsFactory, prom_text

factory = MetricsFactory("my_service")

requests_total = factory.counter("requests_total", "Total requests handled")
requests_total.inc()

queue_depth = factory.gauge("queue_depth", "Current queue depth", labels=["state"])
queue_depth.labels(state="pending").set(3)

response_seconds = factory.histogram(
    "response_seconds", "Response latency", buckets=(0.1, 0.5, 1.0, 5.0)
)
response_seconds.observe(0.23)

# In your /metrics HTTP handler:
body = prom_text()  # bytes, Prometheus text-exposition format
```

Metric names are auto-prefixed and validated: `MetricsFactory("my_service")`
raises `ValueError` unless `service` is alphanumeric/underscore, so every
metric this factory creates is guaranteed to start with `caia_my_service_`.

## What it wraps

| Method | Wraps | Returns |
|---|---|---|
| `.counter(name, doc, labels=())` | `prometheus_client.Counter` | `Counter` |
| `.gauge(name, doc, labels=())` | `prometheus_client.Gauge` | `Gauge` |
| `.histogram(name, doc, labels=(), buckets=None)` | `prometheus_client.Histogram` | `Histogram` |
| `prom_text()` | `prometheus_client.generate_latest()` | `bytes` |

## Tests

```bash
cd python/caia-metrics
pip install -e ".[dev]"
pytest -v
```

6 cases: counter name prefixing, gauge labels present in exposition output,
histogram default buckets, histogram custom buckets, service-name
validation (`ValueError` on invalid chars), and `prom_text()` returning
`bytes`.
