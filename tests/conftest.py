"""Load `bin/frontier` as a module.

It is an extensionless executable so it can be run as `frontier`, which means
importlib has to be told it is Python.
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
from pathlib import Path

import pytest

FRONTIER = Path(__file__).resolve().parents[1] / "skills" / "autopilot" / "bin" / "frontier"


def _load():
    # `frontier` has no .py extension, so a stray py_compile run leaves a
    # `frontiercpython-*.pyc` that can shadow the source. Drop any cached
    # bytecode before loading so tests always read the file on disk.
    importlib.invalidate_caches()
    spec = importlib.util.spec_from_loader(
        "frontier",
        importlib.machinery.SourceFileLoader("frontier", str(FRONTIER)),
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def f():
    return _load()
