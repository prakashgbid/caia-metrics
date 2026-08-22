"""caia-metrics: thin factory that wraps prometheus_client and enforces
CAIA-standard naming (`caia_<service>_...`).

Extracted from 6 CAIA services' metrics.py. Reduces the "same 5-line boiler-
plate metric declaration" pattern to a single, uniform surface.
"""
from __future__ import annotations
from typing import Iterable

from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST


class MetricsFactory:
    def __init__(self, service: str) -> None:
        if not service.replace("_", "").isalnum():
            raise ValueError("service must be alnum/underscore")
        self.service = service

    def _name(self, metric: str) -> str:
        return f"caia_{self.service}_{metric}"

    def counter(self, name: str, doc: str, labels: Iterable[str] = ()) -> Counter:
        return Counter(self._name(name), doc, tuple(labels))

    def gauge(self, name: str, doc: str, labels: Iterable[str] = ()) -> Gauge:
        return Gauge(self._name(name), doc, tuple(labels))

    def histogram(self, name: str, doc: str, labels: Iterable[str] = (), buckets: tuple[float, ...] | None = None) -> Histogram:
        kw = {}
        if buckets is not None:
            kw["buckets"] = buckets
        return Histogram(self._name(name), doc, tuple(labels), **kw)


def prom_text() -> bytes:
    return generate_latest()


__all__ = ["MetricsFactory", "prom_text", "CONTENT_TYPE_LATEST"]
__version__ = "0.1.0"
