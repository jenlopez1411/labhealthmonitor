import pytest

from labmon import runner
from labmon.checks import CheckResult, now_iso
from labmon.config import load_config


def fake(name):
    """Build a fake check function that returns a passing result."""
    return lambda host, *a, **k: CheckResult(host, name, True, "fake", now_iso())


@pytest.fixture
def fake_checks(monkeypatch):
    for name in ["ping", "disk", "cpu", "memory", "port"]:
        monkeypatch.setattr(runner.checks, f"check_{name}", fake(name))


def test_run_host_runs_each_listed_check(fake_checks):
    host = {"name": "h1", "address": "127.0.0.1", "checks": ["ping", "disk", "port"], "port": 80}
    results = runner.run_host(host, {})
    assert [r.check for r in results] == ["ping", "disk", "port"]


def test_unknown_check_raises(fake_checks):
    with pytest.raises(ValueError):
        runner.run_host({"name": "h1", "checks": ["bogus"]}, {})


def test_run_all_covers_every_host(fake_checks):
    config = {
        "thresholds": {},
        "hosts": [
            {"name": "a", "checks": ["ping"]},
            {"name": "b", "checks": ["disk", "cpu"]},
        ],
    }
    assert len(runner.run_all(config)) == 3


def test_load_config_requires_hosts(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("thresholds: {}\n")
    with pytest.raises(ValueError):
        load_config(str(bad))


def test_load_config_reads_hosts(tmp_path):
    good = tmp_path / "good.yaml"
    good.write_text("hosts:\n  - name: h1\n    checks: [ping]\n")
    cfg = load_config(str(good))
    assert cfg["hosts"][0]["name"] == "h1"
    assert cfg["thresholds"] == {}
