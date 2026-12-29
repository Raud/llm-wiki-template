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
import textwrap
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def copy_repo(destination):
    shutil.copytree(
        REPO_ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "lint-report.json"),
    )


def run_lint(root, *args):
    tool = root / "wiki" / "tools" / "wiki_lint.py"
    result = subprocess.run(
        [sys.executable, "-B", str(tool), "--quiet", *args],
        cwd=str(root),
        capture_output=True,
        text=True,
    )
    report_path = root / "wiki" / "logs" / "lint-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    return result, report


def kernel_warnings(report):
    return [item for item in report["warnings"] if item["code"].startswith("kernel-")]


def write_lf(path, text):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(textwrap.dedent(text).lstrip("\n"))


def make_initialized_fixture(root):
    profile = root / "wiki" / "PROFILE.md"
    profile.write_text(
        profile.read_text(encoding="utf-8").replace(
            '"initialized": false', '"initialized": true', 1
        ),
        encoding="utf-8",
    )
    pages = root / "wiki" / "pages"
    for existing in pages.glob("*.md"):
        existing.unlink()
    for rel_path in ("wiki/index/index.jsonl", "wiki/index/sources.jsonl", "wiki/index/decisions.jsonl", "wiki/logs/agent.log.jsonl"):
        (root / rel_path).write_text("", encoding="utf-8")
    write_lf(
        pages / "one.md",
        """
        ---
        template: concept
        status: active
        tags: [topic-a, shared]
        ---

        # One

        ## Summary

        One test page.

        ## Facts

        1. A test fact — `raw/test.md:1`

        ## Sources

        - raw/test.md:1

        ## Change Log

        - 2026-01-01 | agent | test
        """,
    )
    write_lf(
        pages / "two.md",
        """
        ---
        template: concept
        status: active
        tags: [topic-b, shared]
        ---

        # Two

        ## Summary

        Another test page.

        ## Facts

        1. Another test fact — `raw/test.md:1`

        ## Sources

        - raw/test.md:1

        ## Change Log

        - 2026-01-01 | agent | test
        """,
    )
    write_lf(
        pages / "glossary.md",
        """
        ---
        template: glossary
        status: active
        ---

        # Glossary

        ## Summary

        Test glossary.

        ## Terms

        ## Change Log

        - 2026-01-01 | agent | test
        """,
    )
    write_lf(
        pages / "open-questions.md",
        """
        ---
        template: open-questions
        status: active
        ---

        # Open Questions

        ## Summary

        Test open questions.

        ## Open Questions

        ## Change Log

        - 2026-01-01 | agent | test
        """,
    )
    write_lf(
        root / "wiki" / "index.md",
        """
        # Index

        - [One](pages/one.md)
        - [Two](pages/two.md)
        - [Glossary](pages/glossary.md)
        - [Open Questions](pages/open-questions.md)
        """,
    )
    write_lf(root / "raw" / "test.md", "A test source line.\n")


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

    def test_incomplete_manifest_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            path = root / "wiki" / "tools" / "TEMPLATE_MANIFEST.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            del manifest["kernel"]["BOOTSTRAP.md"]
            path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "kernel-manifest-incomplete",
                [item["code"] for item in report["warnings"]],
            )

    def test_missing_system_map_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            (root / "wiki" / "SYSTEM.md").unlink()
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("system-map-missing", [item["code"] for item in report["warnings"]])

    def test_system_map_problems_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            system_map = root / "wiki" / "SYSTEM.md"
            text = system_map.read_text(encoding="utf-8").replace("tags: [meta]", "tags: []", 1)
            text += "\n- [missing](tools/missing.py)\n"
            system_map.write_text(text, encoding="utf-8")
            (root / "wiki" / "tools" / "unlisted.py").write_text("# test\n", encoding="utf-8")
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            codes = {item["code"] for item in report["warnings"]}
            self.assertIn("system-map-no-meta", codes)
            self.assertIn("system-map-broken-link", codes)
            self.assertIn("system-map-incomplete", codes)

    def test_domain_executables_are_optional_for_the_service_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            executables = root / "wiki" / "tools" / "executables"
            executables.mkdir()
            (executables / "domain-script.ps1").write_text("# test\n", encoding="utf-8")
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn(
                "system-map-incomplete",
                [item["code"] for item in report["warnings"]],
            )

    def test_tag_stats_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            make_initialized_fixture(root)
            result, report = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            stats = report["tag_stats"]
            by_tag = {item["tag"]: item["count"] for item in stats["by_tag"]}
            self.assertEqual(by_tag, {"shared": 2, "topic-a": 1, "topic-b": 1})
            self.assertEqual(set(stats["singleton_tags"]), {"topic-a", "topic-b"})
            self.assertEqual(
                set(stats["untagged_pages"]),
                {"wiki/pages/glossary.md", "wiki/pages/open-questions.md"},
            )

    def test_lint_is_read_only_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "wiki"
            copy_repo(root)
            make_initialized_fixture(root)
            log = root / "wiki" / "logs" / "agent.log.jsonl"
            before = log.read_bytes()
            result, _ = run_lint(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(log.read_bytes(), before)
            result, _ = run_lint(root, "--log")
            self.assertEqual(result.returncode, 0, result.stderr)
            after_log = log.read_bytes()
            self.assertNotEqual(after_log, before)
            result, _ = run_lint(root, "--log", "--no-log")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(log.read_bytes(), after_log)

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
