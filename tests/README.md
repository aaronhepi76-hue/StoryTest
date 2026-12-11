# StoryTest Opaque-Box End-to-End Verification Suite

This directory houses the Python 3 standard-library-only opaque-box E2E test suite for **StoryTest**.

## Quick Commands

```bash
# Run all automated opaque-box tests (Tiers 1-4 + any registered Tier 5 tests)
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py

# Run a single tier with structured JSON output
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --tier 1 --json
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --tier 2 --json
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --tier 3 --json
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --tier 4 --json
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --tier 5 --json

# Run Wave 1 E2E tests (Features F1-F6 across Tiers 1-4; combinable with --tier and --json)
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --wave 1 --json

# Run deterministic 5-stage meta-verification (S1 count gates, S2 hygiene,
# S3 100% pass on synthetic compliant repo, S4 12 planted faults, S5 non-mutation)
PYTHONDONTWRITEBYTECODE=1 python3 tests/run_e2e.py --self-test
```

## Suite Layout

- [run_e2e.py](run_e2e.py) — Single CLI entrypoint (`--tier <1|2|3|4|5|all>`, `--wave <1|all>`, `--json`, `--repo-root <path>`, `--self-test`).
- [e2e/__init__.py](e2e/__init__.py) — `@e2e_test` metadata decorator, `E2ETestCase` base class, and target `repo_root` context.
- [e2e/helpers.py](e2e/helpers.py) — Frozen SHA-256 constants, safe subprocess runners (`python3 -B`), markdown link/anchor checker, Jaccard & spoiler-span detectors, and scratch workspace scaffolding helpers.
- [e2e/fixtures.py](e2e/fixtures.py) — Contract-compliant synthetic repository builder and 12-point planted-fault kill matrix (`PF-01`..`PF-12`) used by `--self-test`.
- [e2e/test_tier1_features.py](e2e/test_tier1_features.py) — **60** happy-path behavioral tests (`6` per feature `F1`–`F10`, `T1-F1-01`..`T1-F10-06`).
- [e2e/test_tier2_negative.py](e2e/test_tier2_negative.py) — **60** boundary, corner, and negative tests (`6` per feature `F1`–`F10`, `T2-F1-01`..`T2-F10-06`), executing 100% of mutations inside `tempfile.TemporaryDirectory()`.
- [e2e/test_tier3_combinations.py](e2e/test_tier3_combinations.py) — **18** multi-step cross-feature interaction pipelines (`T3-INT-01`..`T3-INT-18`).
- [e2e/test_tier4_scenarios.py](e2e/test_tier4_scenarios.py) — **8** realistic end-user application journeys (`T4-SCEN-01`..`T4-SCEN-08`), including spoiler-free verification of `projects/unseen-orchard/` and audits of `projects/example-new-story/` and `projects/example-draft-revision/`.
- [e2e/test_tier5_adversarial.py](e2e/test_tier5_adversarial.py) — Extensible Tier 5 adversarial regression registry ready for additional `test_*` methods.

## Hygiene & Non-Mutation Guarantees

1. **Zero Working-Tree Mutation**: `run_e2e.py` sets `sys.dont_write_bytecode = True` and `PYTHONDONTWRITEBYTECODE=1` before importing modules and executes all subprocesses with `python3 -B`, leaving zero `__pycache__/` or scratch files anywhere in the repository.
2. **Complete Sandbox Isolation**: Every workspace initialization, prose edit order, oversized file probe, and negative fault injection runs exclusively inside `tempfile.TemporaryDirectory()`.
3. **Spoiler-Free Integrity**: Verification of `projects/unseen-orchard/` uses exact SHA-256 digests and word-window index checks without ever embedding or printing story prose.
