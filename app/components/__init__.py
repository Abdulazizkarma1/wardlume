"""Shared components and import setup for the nested Streamlit entry point."""

import sys
from pathlib import Path

# Community Cloud starts the script inside app/. Keep the sibling package
# importable on every page, including when a visitor opens a page directly.
repository_root = str(Path(__file__).resolve().parents[2])
if repository_root not in sys.path:
    sys.path.insert(0, repository_root)
