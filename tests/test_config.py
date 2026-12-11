from dataclasses import FrozenInstanceError

import pytest

from prod_async_fetcher.config import Config


def test_config_defaults():
    cfg = Config()
    assert cfg.concurrency == 3
    assert cfg.requests_per_sec_per_host == 10.0
    assert cfg.timeout_secs == 10.0
    assert cfg.max_attempts == 4


def test_config_is_immutable():
    cfg = Config()
    with pytest.raises(FrozenInstanceError):
        cfg.concurrency = 5


@pytest.mark.parametrize(
    "kwargs",
    [
        {"concurrency": 0},
        {"requests_per_sec_per_host": 0},
        {"timeout_secs": 0},
        {"max_attempts": 0},
        {"user_agent": "   "},
    ],
)
def test_config_rejects_invalid_values(kwargs):
    with pytest.raises(ValueError):
        Config(**kwargs)
