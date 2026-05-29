"""Test-local conftest — adds app/ to sys.path so tool modules resolve."""

import os
import sys
from pathlib import Path

# Add app/ to sys.path for peer-level imports (mirrors runtime environment)
APP_DIR = str(Path(__file__).parent.parent / "app")
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Set data directories for local test runs
os.environ.setdefault(
    "DATA_DIR",
    str(Path(__file__).parent.parent / "data" / "csv"),
)
os.environ.setdefault(
    "DOCS_DIR",
    str(Path(__file__).parent.parent / "data" / "docs"),
)
