"""Integration tests for the scanner."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from vacoder.core.scanner import scan


class TestScannerIntegration:
    def test_well_configured_high_score(self, well_configured: Path):
        report = scan(well_configured)
        assert report.overall_score >= 70
        assert len(report.categories) == 5

    def test_bare_repo_low_score(self, bare_repo: Path):
        report = scan(bare_repo)
        assert report.overall_score <= 30

    def test_score_difference(self, well_configured: Path, bare_repo: Path):
        good = scan(well_configured)
        bad = scan(bare_repo)
        assert good.overall_score - bad.overall_score >= 40

    def test_all_results_have_valid_status(self, well_configured: Path):
        report = scan(well_configured)
        for r in report.results:
            assert r.status in ("PASS", "FAIL", "NA")


class TestCLIIntegration:
    def test_scan_json_output(self, well_configured: Path):
        result = subprocess.run(
            [sys.executable, "-m", "vacoder", str(well_configured), "scan", "--json"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "overall_score" in data
        assert "categories" in data
        assert "results" in data

    def test_scan_bare_repo_json(self, bare_repo: Path):
        result = subprocess.run(
            [sys.executable, "-m", "vacoder", str(bare_repo), "scan", "--json"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["overall_score"] <= 30
