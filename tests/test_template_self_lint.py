"""Self-lint tests for the wiki template.

Run from the repository root:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def copy_repo(destination):
    shutil.copytree(
        REPO_ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "lint-report.json"),
    )


def run_lint(root):
    tool = root / "wiki" / "tools" / "wiki_lint.py"
    result = subprocess.run(
        [sys.executable, "-B", str(tool), "--quiet"],
        cwd=str(root),
        capture_output=True,
        text=True,
    )
    report_path = root / "wiki" / "logs" / "lint-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    return result, report


def kernel_warnings(report):
    return [item for item in report["warnings"] if item["code"].startswith("kernel-")]


class SelfLintTests(unittest.TestCase):
    def test_current_tree_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(report["errors"], [])
            self.assertEqual(report["warnings"], [])

    def test_crlf_checkout_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            manifest = json.loads(
                (root / "wiki" / "tools" / "TEMPLATE_MANIFEST.json").read_text(encoding="utf-8")
            )
            for rel_path in manifest["kernel"]:
                path = root / rel_path
                data = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                path.write_bytes(data)
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(report["errors"], [])
            self.assertEqual(report["warnings"], [])
            self.assertEqual(kernel_warnings(report), [])

    def test_local_kernel_patch_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            path = root / "BOOTSTRAP.md"
            path.write_text(path.read_text(encoding="utf-8") + "\nLocal patch.\n", encoding="utf-8")
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            modified = [
                item
                for item in report["warnings"]
                if item["code"] == "kernel-local-modification"
            ]
            self.assertTrue(modified)
            self.assertIn("BOOTSTRAP.md", [item.get("path") for item in modified])

    def test_missing_manifest_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            (root / "wiki" / "tools" / "TEMPLATE_MANIFEST.json").unlink()
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "kernel-manifest-missing",
                [item["code"] for item in report["warnings"]],
            )

    def test_version_sources_agree(self):
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        marker = re.search(
            r"<!--\s*template-version:\s*([0-9]+(?:\.[0-9]+)*)\s*-->", agents
        )
        self.assertIsNotNone(marker)
        lint = (REPO_ROOT / "wiki" / "tools" / "wiki_lint.py").read_text(encoding="utf-8")
        tool_version = re.search(r'^TEMPLATE_VERSION\s*=\s*"([^"]+)"', lint, re.MULTILINE)
        self.assertIsNotNone(tool_version)
        manifest = json.loads(
            (REPO_ROOT / "wiki" / "tools" / "TEMPLATE_MANIFEST.json").read_text(encoding="utf-8")
        )
        self.assertEqual(marker.group(1), tool_version.group(1))
        self.assertEqual(marker.group(1), manifest["template_version"])


if __name__ == "__main__":
    unittest.main()
