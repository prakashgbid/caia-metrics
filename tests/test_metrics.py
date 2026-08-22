import pytest

from caia_metrics import MetricsFactory, prom_text


@pytest.fixture(autouse=True)
def _isolate_registry():
    from prometheus_client import REGISTRY
    yield
    # can't easily reset REGISTRY between tests; use unique names below


def test_counter_prefix_uses_caia_service():
    f = MetricsFactory("svc_alpha")
    c = f.counter("hits_total", "hits")
    assert c._name == "caia_svc_alpha_hits"  # prometheus_client strips _total suffix internally


def test_gauge_labels_present():
    f = MetricsFactory("svc_beta")
    g = f.gauge("depth", "queue depth", ["state"])
    g.labels(state="new").set(3)
    body = prom_text().decode()
    assert "caia_svc_beta_depth" in body
    assert 'state="new"' in body


def test_histogram_default_buckets_work():
    f = MetricsFactory("svc_gamma")
    h = f.histogram("latency_seconds", "latency")
    h.observe(0.1)
    body = prom_text().decode()
    assert "caia_svc_gamma_latency_seconds" in body


def test_histogram_custom_buckets():
    f = MetricsFactory("svc_delta")
    h = f.histogram("size_bytes", "size", buckets=(1.0, 10.0, 100.0))
    h.observe(5)
    body = prom_text().decode()
    assert "caia_svc_delta_size_bytes" in body


def test_service_name_validated():
    with pytest.raises(ValueError):
        MetricsFactory("bad name!")


def test_prom_text_returns_bytes():
    assert isinstance(prom_text(), bytes)
