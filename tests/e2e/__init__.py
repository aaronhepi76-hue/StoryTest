"""StoryTest opaque-box E2E test suite package (Python 3 standard library only)."""

import os
import sys
from pathlib import Path
import unittest

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

DEFAULT_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
_ACTIVE_REPO_ROOT: Path = DEFAULT_REPO_ROOT


def set_active_repo_root(path: Path) -> None:
    """Set the target repository root inspected by E2E tests."""
    global _ACTIVE_REPO_ROOT
    _ACTIVE_REPO_ROOT = Path(path).resolve()


def get_active_repo_root() -> Path:
    """Return the active target repository root."""
    return _ACTIVE_REPO_ROOT


def e2e_test(test_id: str, tier: int, feature: str, features=None):
    """Attach structured tier/feature metadata to a unittest test method."""

    def decorator(func):
        func._e2e_id = test_id
        func._e2e_tier = int(tier)
        func._e2e_feature = feature
        func._e2e_features = tuple(features) if features else (feature,)
        return func

    return decorator


class E2ETestCase(unittest.TestCase):
    """Base TestCase providing opaque-box target repo_root access."""

    @property
    def repo_root(self) -> Path:
        return get_active_repo_root()

    def require_file(self, rel_or_abs, msg: str = "") -> Path:
        path = Path(rel_or_abs)
        if not path.is_absolute():
            path = self.repo_root / path
        detail = msg or f"Expected file is missing: {path}"
        self.assertTrue(path.is_file(), detail)
        return path

    def require_dir(self, rel_or_abs, msg: str = "") -> Path:
        path = Path(rel_or_abs)
        if not path.is_absolute():
            path = self.repo_root / path
        detail = msg or f"Expected directory is missing: {path}"
        self.assertTrue(path.is_dir(), detail)
        return path
