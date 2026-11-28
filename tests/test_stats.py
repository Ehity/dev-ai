"""Unit tests for the stats command (dev_ai.commands.stats)."""

from dev_ai.commands import stats


def test_stats_no_records_returns_1(monkeypatch):
    """Returns 1 when there are no usage records."""
    monkeypatch.setattr(stats.usage_tracker, "query", lambda **kw: [])
    monkeypatch.setattr(stats.console, "print", lambda *a, **k: None)
    assert stats.stats() == 1


def test_stats_no_records_today_returns_1(monkeypatch):
    """Returns 1 when --today filter yields no records."""
    monkeypatch.setattr(stats.usage_tracker, "query", lambda **kw: [])
    monkeypatch.setattr(stats.console, "print", lambda *a, **k: None)
    assert stats.stats(today=True) == 1


def test_stats_no_records_model_returns_1(monkeypatch):
    """Returns 1 when --model filter yields no records."""
    monkeypatch.setattr(stats.usage_tracker, "query", lambda **kw: [])
    monkeypatch.setattr(stats.console, "print", lambda *a, **k: None)
    assert stats.stats(model="gpt-4o") == 1


def test_stats_with_records_returns_0(monkeypatch):
    """Returns 0 and prints summary when records exist."""
    record = {
        "command": "ask",
        "model": "gpt-4o",
        "in": 100,
        "out": 200,
        "ms": 1000,
        "status": "ok",
    }
    monkeypatch.setattr(
        stats.usage_tracker,
        "query",
        lambda **kw: [record],
    )
    monkeypatch.setattr(stats.console, "print", lambda *a, **k: None)
    monkeypatch.setattr(
        stats.usage_tracker,
        "aggregate",
        lambda records: {
            "requests": 1,
            "in": 100,
            "out": 200,
            "total": 300,
            "errors": 0,
            "avg_ms": 1000,
        },
    )
    assert stats.stats() == 0


def test_stats_with_model_filter(monkeypatch):
    """Passes model filter through to usage_tracker.query."""
    captured = {}

    def fake_query(today=False, model=None):
        captured["today"] = today
        captured["model"] = model
        return []

    monkeypatch.setattr(stats.usage_tracker, "query", fake_query)
    monkeypatch.setattr(stats.console, "print", lambda *a, **k: None)
    stats.stats(today=True, model="gpt-4o-mini")
    assert captured["today"] is True
    assert captured["model"] == "gpt-4o-mini"
