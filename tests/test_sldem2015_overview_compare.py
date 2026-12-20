import json
from pathlib import Path
import tempfile
import unittest

from scripts.sldem2015_overview_compare import (
    ALGORITHM_VERSION,
    SCHEMA_VERSION,
    SITES,
    aggregate_results,
    fingerprint,
    write_summary,
)


class OverviewComparisonCheckpointTests(unittest.TestCase):
    def row(self, site, source_fingerprint):
        return {
            "schema_version": SCHEMA_VERSION,
            "algorithm_version": ALGORITHM_VERSION,
            "fingerprint": source_fingerprint,
            "site": site,
            "valid": 256,
            "bias_m": 0.0,
            "mae_m": 1.0,
            "rmse_m": 1.0,
            "p95_abs_m": 2.0,
            "max_abs_m": 3.0,
        }

    def test_fingerprint_changes_when_either_source_changes(self):
        a = "a" * 64
        b = "b" * 64
        self.assertEqual(fingerprint(a, b), fingerprint(a, b))
        self.assertNotEqual(fingerprint(a, b), fingerprint("c" * 64, b))
        self.assertNotEqual(fingerprint(a, b), fingerprint(a, "d" * 64))

    def test_aggregates_exact_five_consistent_results(self):
        fp = "f" * 64
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for site in SITES:
                path = Path(directory) / f"{site}.json"
                path.write_text(json.dumps(self.row(site, fp)), encoding="utf-8")
                paths.append(path)
            rows = aggregate_results(paths)
            self.assertEqual([row["site"] for row in rows], list(SITES))
            summary = Path(directory) / "summary.md"
            write_summary(rows, summary)
            self.assertIn("not a native 512-ppd comparison", summary.read_text())

    def test_rejects_missing_window(self):
        fp = "f" * 64
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for site in list(SITES)[:-1]:
                path = Path(directory) / f"{site}.json"
                path.write_text(json.dumps(self.row(site, fp)), encoding="utf-8")
                paths.append(path)
            with self.assertRaisesRegex(ValueError, "exactly one result"):
                aggregate_results(paths)

    def test_rejects_mixed_source_fingerprints(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for index, site in enumerate(SITES):
                path = Path(directory) / f"{site}.json"
                path.write_text(json.dumps(self.row(site, str(index) * 64)), encoding="utf-8")
                paths.append(path)
            with self.assertRaisesRegex(ValueError, "inconsistent source fingerprints"):
                aggregate_results(paths)

    def test_rejects_duplicate_windows(self):
        fp = "f" * 64
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for index, site in enumerate(list(SITES)[:-1] + [list(SITES)[0]]):
                path = Path(directory) / f"{index}.json"
                path.write_text(json.dumps(self.row(site, fp)), encoding="utf-8")
                paths.append(path)
            with self.assertRaisesRegex(ValueError, "exactly one result"):
                aggregate_results(paths)


if __name__ == "__main__":
    unittest.main()
