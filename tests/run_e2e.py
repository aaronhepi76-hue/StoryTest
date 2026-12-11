#!/usr/bin/env python3
"""StoryTest Opaque-Box Requirement-Driven E2E Test Runner (Python 3 stdlib only)."""

import os
import sys

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import argparse
import inspect
import io
import json
from pathlib import Path
import subprocess
import tempfile
import time
import traceback
import unittest

DEFAULT_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(DEFAULT_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(DEFAULT_REPO_ROOT))

from tests.e2e import set_active_repo_root  # noqa: E402
from tests.e2e.fixtures import (  # noqa: E402
    PLANTED_FAULT_SPECS,
    build_compliant_repo,
    planted_fault_context,
)
from tests.e2e.helpers import (  # noqa: E402
    discover_unexpected_dot_dirs,
    find_pycache_paths,
    snapshot_repo_tree,
)
from tests.e2e import (  # noqa: E402
    test_tier1_features,
    test_tier2_negative,
    test_tier3_combinations,
    test_tier4_scenarios,
    test_tier5_adversarial,
)

TIER_MODULES = {
    1: test_tier1_features,
    2: test_tier2_negative,
    3: test_tier3_combinations,
    4: test_tier4_scenarios,
    5: test_tier5_adversarial,
}

WAVE_FEATURES = {
    "1": frozenset({"F1", "F2", "F3", "F4", "F5", "F6"}),
    "all": None,
}


def discover_test_records(tier_filter: str = "all", only_ids=None, wave_filter: str = "all") -> list:
    """Discover registered unittest test methods across requested tier(s) and milestone wave."""
    selected_tiers = [1, 2, 3, 4, 5] if tier_filter == "all" else [int(tier_filter)]
    only_set = set(only_ids) if only_ids is not None else None
    allowed_features = WAVE_FEATURES.get(wave_filter)
    records = []

    for tier_num in selected_tiers:
        mod = TIER_MODULES[tier_num]
        t5_seq = 0
        for _, cls in sorted(inspect.getmembers(mod, inspect.isclass), key=lambda x: x[0]):
            if not issubclass(cls, unittest.TestCase) or cls.__module__ != mod.__name__:
                continue
            for method_name in sorted(dir(cls)):
                if not method_name.startswith("test_"):
                    continue
                fn = getattr(cls, method_name)
                if not callable(fn):
                    continue
                t5_seq += 1
                t_tier = int(getattr(fn, "_e2e_tier", tier_num))
                t_feat = str(getattr(fn, "_e2e_feature", f"T{tier_num}"))
                t_id = str(getattr(fn, "_e2e_id", f"T{tier_num}-ADV-{t5_seq:02d}"))
                if allowed_features is not None and t_feat not in allowed_features:
                    continue
                if only_set is not None and t_id not in only_set:
                    continue
                records.append(
                    {
                        "id": t_id,
                        "name": f"{cls.__name__}.{method_name}",
                        "method_name": method_name,
                        "cls": cls,
                        "tier": t_tier,
                        "feature": t_feat,
                    }
                )
    records.sort(key=lambda r: (r["tier"], r["id"], r["name"]))
    return records


def execute_single_record(record: dict) -> dict:
    """Execute one unittest TestCase method cleanly and capture timing & status."""
    instance = record["cls"](record["method_name"])
    result = unittest.TestResult()
    t0 = time.perf_counter()
    buf_out, buf_err = io.StringIO(), io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    try:
        sys.stdout, sys.stderr = buf_out, buf_err
        instance.run(result)
    except Exception:
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "id": record["id"],
            "name": record["name"],
            "tier": record["tier"],
            "feature": record["feature"],
            "status": "ERROR",
            "duration_ms": duration_ms,
            "message": traceback.format_exc().strip(),
        }
    finally:
        sys.stdout, sys.stderr = old_out, old_err

    duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    if result.errors:
        status = "ERROR"
        message = result.errors[0][1].strip()
    elif result.failures:
        status = "FAIL"
        message = result.failures[0][1].strip()
    else:
        status = "PASS"
        message = ""

    return {
        "id": record["id"],
        "name": record["name"],
        "tier": record["tier"],
        "feature": record["feature"],
        "status": status,
        "duration_ms": duration_ms,
        "message": message,
    }


def run_suite(repo_root: Path, tier: str = "all", only_ids=None, wave: str = "all") -> dict:
    """Run selected E2E tests against repo_root and return structured report dictionary."""
    target_root = Path(repo_root).resolve()
    set_active_repo_root(target_root)
    records = discover_test_records(tier_filter=tier, only_ids=only_ids, wave_filter=wave)

    results = []
    by_tier = {}
    by_feature = {}
    passed = failed = errors = 0

    for rec in records:
        outcome = execute_single_record(rec)
        results.append(outcome)

        t_key = f"tier_{outcome['tier']}"
        f_key = outcome["feature"]
        for bucket_map, key in ((by_tier, t_key), (by_feature, f_key)):
            if key not in bucket_map:
                bucket_map[key] = {"total": 0, "passed": 0, "failed": 0, "errors": 0}
            bucket_map[key]["total"] += 1

        if outcome["status"] == "PASS":
            passed += 1
            by_tier[t_key]["passed"] += 1
            by_feature[f_key]["passed"] += 1
        elif outcome["status"] == "FAIL":
            failed += 1
            by_tier[t_key]["failed"] += 1
            by_feature[f_key]["failed"] += 1
        else:
            errors += 1
            by_tier[t_key]["errors"] += 1
            by_feature[f_key]["errors"] += 1

    ok = (failed == 0) and (errors == 0)
    return {
        "ok": ok,
        "repo_root": str(target_root),
        "tier": tier,
        "wave": wave,
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "by_tier": dict(sorted(by_tier.items())),
            "by_feature": dict(sorted(by_feature.items())),
        },
        "results": results,
    }


def print_human_report(report: dict) -> None:
    s = report["summary"]
    print(
        f"StoryTest E2E Verification Suite (repo_root={report['repo_root']}, "
        f"tier={report['tier']}, wave={report.get('wave', 'all')})"
    )
    print("=" * 88)
    for item in report["results"]:
        mark = item["status"]
        print(f"[{mark:5s}] {item['id']:10s} (T{item['tier']} {item['feature']:3s}) {item['name']} [{item['duration_ms']:.1f}ms]")
        if mark != "PASS" and item["message"]:
            last_line = item["message"].splitlines()[-1]
            print(f"        -> {last_line}")
    print("-" * 88)
    print(
        f"SUMMARY: total={s['total']} passed={s['passed']} failed={s['failed']} errors={s['errors']} "
        f"verdict={'PASS' if report['ok'] else 'FAIL'}"
    )


def run_self_test(as_json: bool = False) -> int:
    """Execute 5-stage deterministic harness & meta-suite verification (S1..S5)."""
    t_start = time.perf_counter()
    stages_report = []

    def record_stage(stage_id: str, ok: bool, details: dict):
        stages_report.append({"stage": stage_id, "ok": bool(ok), **details})

    # -------------------------------------------------------------------------
    # Stage S1: Suite Discovery, Count Thresholds, Unique IDs & CLI Exit Codes
    # -------------------------------------------------------------------------
    all_recs = discover_test_records("all")
    ids = [r["id"] for r in all_recs]
    unique_ids_ok = len(ids) == len(set(ids))

    t1 = [r for r in all_recs if r["tier"] == 1]
    t2 = [r for r in all_recs if r["tier"] == 2]
    t3 = [r for r in all_recs if r["tier"] == 3]
    t4 = [r for r in all_recs if r["tier"] == 4]
    features = [f"F{i}" for i in range(1, 11)]
    t1_per_f = {f: sum(1 for r in t1 if r["feature"] == f) for f in features}
    t2_per_f = {f: sum(1 for r in t2 if r["feature"] == f) for f in features}

    wave1_recs = discover_test_records("all", wave_filter="1")
    wave1_features_ok = len(wave1_recs) >= 70 and all(r["feature"] in WAVE_FEATURES["1"] for r in wave1_recs)

    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    t5_cli = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--tier", "5", "--wave", "1", "--json"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    t5_wave_json_ok = False
    if t5_cli.returncode == 0 and (t5_cli.stdout or "").strip():
        try:
            t5_wave_json_ok = json.loads(t5_cli.stdout).get("wave") == "1"
        except json.JSONDecodeError:
            t5_wave_json_ok = False

    bad_tier_cli = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--tier", "99"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    bad_wave_cli = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--wave", "99"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    s1_ok = (
        unique_ids_ok
        and len(t1) >= 50
        and all(c >= 5 for c in t1_per_f.values())
        and len(t2) >= 50
        and all(c >= 5 for c in t2_per_f.values())
        and len(t3) >= 15
        and len(t4) >= 6
        and (len(t1) + len(t2) + len(t3) + len(t4)) >= 121
        and wave1_features_ok
        and t5_cli.returncode == 0
        and t5_wave_json_ok
        and bad_tier_cli.returncode == 2
        and bad_wave_cli.returncode == 2
    )
    record_stage(
        "S1_discovery_and_count_gates",
        s1_ok,
        {
            "tier_counts": {"T1": len(t1), "T2": len(t2), "T3": len(t3), "T4": len(t4)},
            "total_t1_t4": len(t1) + len(t2) + len(t3) + len(t4),
            "wave1_count": len(wave1_recs),
            "unique_ids": unique_ids_ok,
            "t1_min_per_feature": min(t1_per_f.values()),
            "t2_min_per_feature": min(t2_per_f.values()),
            "tier5_exit_code": t5_cli.returncode,
            "wave1_json_field_ok": t5_wave_json_ok,
            "invalid_tier_exit_code": bad_tier_cli.returncode,
            "invalid_wave_exit_code": bad_wave_cli.returncode,
        },
    )

    # -------------------------------------------------------------------------
    # Stage S2: Zero Hidden Dot-Folder Token & Zero Bytecode in tests/**
    # -------------------------------------------------------------------------
    tests_dir = DEFAULT_REPO_ROOT / "tests"
    unexpected_dot_dirs = discover_unexpected_dot_dirs(DEFAULT_REPO_ROOT)
    token_hits = []
    for p in sorted(tests_dir.rglob("*")):
        if p.is_file():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for hidden_name in unexpected_dot_dirs:
                if hidden_name in txt:
                    token_hits.append(f"{p.relative_to(DEFAULT_REPO_ROOT)} ({hidden_name})")
    pycache_hits = find_pycache_paths(tests_dir)
    s2_ok = (len(token_hits) == 0) and (len(pycache_hits) == 0)
    record_stage(
        "S2_tests_hygiene_and_zero_bytecode",
        s2_ok,
        {"hidden_token_hits": token_hits, "pycache_hits": pycache_hits},
    )

    # -------------------------------------------------------------------------
    # Stage S3 & S4: 100% Pass on Synthetic Compliant Repo + 12 Planted Faults
    # -------------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        synthetic_root = build_compliant_repo(Path(tmp) / "compliant_repo", DEFAULT_REPO_ROOT)
        s3_report = run_suite(repo_root=synthetic_root, tier="all")
        s3_failures = [
            {"id": r["id"], "status": r["status"], "message": r["message"].splitlines()[-1] if r["message"] else ""}
            for r in s3_report["results"]
            if r["status"] != "PASS"
        ]
        s3_ok = (
            s3_report["ok"]
            and s3_report["summary"]["total"] >= 121
            and s3_report["summary"]["failed"] == 0
            and s3_report["summary"]["errors"] == 0
        )
        record_stage(
            "S3_compliant_synthetic_repo_100pct_pass",
            s3_ok,
            {"summary": s3_report["summary"], "failures": s3_failures},
        )

        fault_outcomes = []
        s4_all_killed = True
        for fault_id, desc, target_test_ids in PLANTED_FAULT_SPECS:
            with planted_fault_context(synthetic_root, fault_id):
                pf_report = run_suite(repo_root=synthetic_root, tier="all", only_ids=target_test_ids)
            failed_ids = [r["id"] for r in pf_report["results"] if r["status"] == "FAIL"]
            error_ids = [r["id"] for r in pf_report["results"] if r["status"] == "ERROR"]
            killed = (
                (not pf_report["ok"])
                and len(error_ids) == 0
                and set(target_test_ids).issubset(set(failed_ids))
            )
            if not killed:
                s4_all_killed = False
            fault_outcomes.append(
                {
                    "fault_id": fault_id,
                    "description": desc,
                    "expected_failed_ids": list(target_test_ids),
                    "actual_failed_ids": failed_ids,
                    "error_ids": error_ids,
                    "killed": killed,
                }
            )
        record_stage(
            "S4_planted_fault_kill_matrix",
            s4_all_killed,
            {
                "total_faults": len(PLANTED_FAULT_SPECS),
                "killed_faults": sum(1 for f in fault_outcomes if f["killed"]),
                "faults": fault_outcomes,
            },
        )

    # -------------------------------------------------------------------------
    # Stage S5: Live Repository Non-Mutation & Zero-Bytecode Proof
    # -------------------------------------------------------------------------
    snap_before = snapshot_repo_tree(DEFAULT_REPO_ROOT)
    pycache_before = set(find_pycache_paths(DEFAULT_REPO_ROOT))
    live_probe = run_suite(repo_root=DEFAULT_REPO_ROOT, tier="1", only_ids=("T1-F2-01", "T1-F3-01", "T1-F3-05"))
    snap_after = snapshot_repo_tree(DEFAULT_REPO_ROOT)
    pycache_after = set(find_pycache_paths(DEFAULT_REPO_ROOT))
    set_active_repo_root(DEFAULT_REPO_ROOT)

    added_files = sorted(set(snap_after) - set(snap_before))
    deleted_files = sorted(set(snap_before) - set(snap_after))
    modified_files = sorted(k for k in (set(snap_before) & set(snap_after)) if snap_before[k] != snap_after[k])
    new_pycache = sorted(pycache_after - pycache_before)
    s5_ok = (
        not added_files
        and not deleted_files
        and not modified_files
        and not new_pycache
        and live_probe["summary"]["errors"] == 0
    )
    record_stage(
        "S5_live_working_tree_non_mutation",
        s5_ok,
        {
            "added_files": added_files,
            "deleted_files": deleted_files,
            "modified_files": modified_files,
            "new_pycache": new_pycache,
            "probe_errors": live_probe["summary"]["errors"],
        },
    )

    overall_ok = all(st["ok"] for st in stages_report)
    elapsed_s = round(time.perf_counter() - t_start, 2)
    payload = {
        "ok": overall_ok,
        "mode": "self-test",
        "elapsed_seconds": elapsed_s,
        "stages": stages_report,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"StoryTest E2E --self-test ({elapsed_s:.2f}s)")
        print("=" * 72)
        for st in stages_report:
            verdict = "PASS" if st["ok"] else "FAIL"
            print(f"[{verdict}] {st['stage']}")
            if not st["ok"]:
                print(f"       details={json.dumps(st)}")
        print("-" * 72)
        print(f"SELF-TEST VERDICT: {'PASS (100%)' if overall_ok else 'FAIL'}")
    return 0 if overall_ok else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run StoryTest opaque-box E2E verification suite.")
    parser.add_argument(
        "--tier",
        default="all",
        choices=("1", "2", "3", "4", "5", "all"),
        help="Run a single tier (1..5) or all tiers (default: all).",
    )
    parser.add_argument(
        "--wave",
        default="all",
        choices=("1", "all"),
        help="Filter executed tests by milestone wave: '1' (Wave 1 features F1-F6) or 'all' (default: all).",
    )
    parser.add_argument("--json", action="store_true", help="Emit structured JSON report to stdout.")
    parser.add_argument(
        "--repo-root",
        default=str(DEFAULT_REPO_ROOT),
        help="Target repository root directory (defaults to StoryTest root).",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run 5-stage meta-verification (count gates, hygiene, compliant fixture pass, 12 planted faults, non-mutation).",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test(as_json=args.json)

    report = run_suite(repo_root=Path(args.repo_root), tier=args.tier, wave=args.wave)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
