"""Pytest configuration and shared fixtures for the estorides test suite."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

# Make the project importable when running `pytest` from any cwd.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Never read or write the real ~/.config/estorides of whoever runs the tests.
os.environ["ESTORIDES_USER_DIR"] = tempfile.mkdtemp(prefix="estorides_test_user_")
