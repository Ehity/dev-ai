"""Unit tests for the config command (dev_ai.commands.config)."""

from dev_ai.commands import config


def test_mask_key_empty():
    """Empty key reports as 'not set'."""
    assert config.mask_key("") == "not set"


def test_mask_key_short():
    """Short keys show first char + '***'."""
    assert config.mask_key("abc") == "a***"


def test_mask_key_long():
    """Long keys show 4 chars + '***' + 4 chars."""
    assert config.mask_key("sk-1234567890abcdef") == "sk-1***cdef"


def test_mask_key_exactly_8():
    """8-char keys use the short-key branch."""
    assert config.mask_key("12345678") == "1***"


def test_setting_keys_known():
    """SETTING_KEYS maps CLI options to env variable names."""
    assert config.SETTING_KEYS == {"model": "DEV_AI_MODEL", "lang": "DEV_AI_LANG"}


def test_build_config_table_returns_table(monkeypatch):
    """build_config_table returns a Rich Table."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test1234")
    table = config.build_config_table()
    assert table is not None
    assert table.title == "dev-ai configuration"


def test_show_config_prints_table(monkeypatch):
    """show_config prints via console."""
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.show_config() is None


def test_set_config_unknown_setting_ignored(monkeypatch, capsys):
    """Unknown setting keys are ignored with a warning."""
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    monkeypatch.setattr(config, "print_warning", lambda *a, **k: None)
    result = config.set_config({"unknown": "value"})
    assert result is True


def test_set_config_save_error_returns_false(monkeypatch, capsys):
    """OSError during save returns False."""
    monkeypatch.setattr(config, "print_error", lambda *a, **k: None)

    def raise_oserror(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(config.app_config, "set_env_value", raise_oserror)
    assert config.set_config({"model": "gpt-4o"}) is False


def test_config_no_updates_shows_table(monkeypatch):
    """config() with no args shows the table and returns 0."""
    monkeypatch.setattr(config, "show_config", lambda: None)
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.config() == 0


def test_config_empty_values_return_1(monkeypatch):
    """Passing only empty values returns 1."""
    monkeypatch.setattr(config, "print_error", lambda *a, **k: None)
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.config(model="", lang="") == 1


def test_config_update_model(monkeypatch):
    """Updating the model saves it via set_config."""
    captured = {}

    def fake_set_config(updates):
        captured.update(updates)
        return True

    monkeypatch.setattr(config, "set_config", fake_set_config)
    monkeypatch.setattr(config, "show_config", lambda: None)
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.config(model="gpt-4o") == 0
    assert captured == {"model": "gpt-4o"}


def test_config_update_lang(monkeypatch):
    """Updating the language saves it via set_config."""
    captured = {}

    def fake_set_config(updates):
        captured.update(updates)
        return True

    monkeypatch.setattr(config, "set_config", fake_set_config)
    monkeypatch.setattr(config, "show_config", lambda: None)
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.config(lang="ru") == 0
    assert captured == {"lang": "ru"}


def test_config_update_both(monkeypatch):
    """Updating both model and lang saves both."""
    captured = {}

    def fake_set_config(updates):
        captured.update(updates)
        return True

    monkeypatch.setattr(config, "set_config", fake_set_config)
    monkeypatch.setattr(config, "show_config", lambda: None)
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.config(model="gpt-4o", lang="ru") == 0
    assert captured == {"model": "gpt-4o", "lang": "ru"}


def test_config_set_config_failure_returns_1(monkeypatch):
    """set_config failure makes config() return 1."""
    monkeypatch.setattr(config, "set_config", lambda updates: False)
    monkeypatch.setattr(config.console, "print", lambda *a, **k: None)
    assert config.config(model="gpt-4o") == 1
