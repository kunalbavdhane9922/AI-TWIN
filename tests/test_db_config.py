import os
import sys
from unittest.mock import MagicMock
sys.modules['sqlalchemy'] = MagicMock()
sys.modules['sqlalchemy.ext.declarative'] = MagicMock()
sys.modules['sqlalchemy.orm'] = MagicMock()

import pytest

def test_db_config_raises_without_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="DATABASE_URL environment variable must be set"):
        # We need to reload the module since it was already imported with Mock
        import importlib
        import database.config
        importlib.reload(database.config)

def test_db_config_succeeds_with_url(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    import importlib
    import database.config
    importlib.reload(database.config)
    assert database.config.DATABASE_URL == "sqlite:///:memory:"
