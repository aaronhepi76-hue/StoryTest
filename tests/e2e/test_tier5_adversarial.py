"""Tier 5 Extensible White-Box Adversarial Hardening Registry (Milestone M5 Phase 2).

Milestone M5 Phase 2 challengers and workers may add `test_*` methods directly to
`Tier5AdversarialTests` (or any additional `E2ETestCase` / `unittest.TestCase` subclass in
this module). Both `@e2e_test("T5-ADV-01", tier=5, feature="F5")` decorated methods and
plain `def test_*(self):` methods are automatically discovered and executed by:
  - `python3 tests/run_e2e.py`
  - `python3 tests/run_e2e.py --tier 5`
  - `python3 tests/run_e2e.py --tier all`

Isolation Rules for Tier 5 Tests:
  1. Never mutate `self.repo_root`; stage all mutations in `tempfile.TemporaryDirectory()`.
  2. Always run subprocesses via `tests.e2e.helpers.run_python` (`PYTHONDONTWRITEBYTECODE=1`).
"""

import sys

sys.dont_write_bytecode = True

from tests.e2e import E2ETestCase, e2e_test  # noqa: F401


class Tier5AdversarialTests(E2ETestCase):
    """Extensible Tier 5 adversarial regression suite populated during Milestone M5 Phase 2."""
