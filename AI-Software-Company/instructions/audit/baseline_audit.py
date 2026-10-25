"""Dependency-free baseline evidence; does not certify either project's readiness."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile


CONTENT_ROOT = Path(__file__).resolve().parents[3]
HANDOFF_ROOT = CONTENT_ROOT / "HistoryProject"
FORGE_ROOT = CONTENT_ROOT / "HistoryForge"
if CONTENT_ROOT.name != "ContentFactory" or not (
    HANDOFF_ROOT / "instructions" / "ENGINEER_BOOTSTRAP.md"
).is_file():
    raise RuntimeError("Unexpected audit workspace")
sys.dont_write_bytecode = True
sys.path.insert(0, str(FORGE_ROOT))

from src.builders.series_creator import SeriesCreator
from src.research.research_consolidator import ResearchConsolidator
from src.research.research_manager import ResearchManager
from src.research.research_planner import ResearchPlanner
from src.research_prompt_builder import ResearchPromptBuilder
from src.script_writer import ScriptWriter


class ExistingBehaviorAudit(unittest.TestCase):
    """Exercise existing local behavior without modifying project content."""

    def test_python_sources_compile(self) -> None:
        sources = sorted((FORGE_ROOT / "src").rglob("*.py"))
        sources += sorted((FORGE_ROOT / "config").rglob("*.py"))
        sources += sorted((HANDOFF_ROOT / "src").rglob("*.py"))
        self.assertTrue(sources)
        for source in sources:
            with self.subTest(source=source.relative_to(CONTENT_ROOT)):
                compile(source.read_bytes(), str(source), "exec")
        print(f"Compiled {len(sources)} Python source files in memory", flush=True)

    def test_series_creation_and_loading(self) -> None:
        with TemporaryDirectory(prefix="historyproject-audit-") as temporary:
            result = SeriesCreator(temporary).create_series({"title": "Audit Series"})
            loaded = ResearchManager(temporary).load_series("audit_series")
            self.assertEqual(loaded["title"], "Audit Series")
            self.assertEqual(loaded["language"], "Hindi")
            self.assertEqual(loaded["subtitle_language"], "English")
            folder = Path(result["series_folder"])
            self.assertTrue(folder.is_relative_to(Path(temporary)))
            self.assertTrue((folder / "Research").is_dir())
            self.assertTrue((folder / "Sources").is_dir())
            self.assertEqual(json.loads(Path(result["series_bible"]).read_text()), loaded)

    def test_missing_series_reports_error(self) -> None:
        with TemporaryDirectory(prefix="historyproject-audit-") as temporary:
            with self.assertRaises(FileNotFoundError):
                ResearchManager(temporary).load_series("missing")

    def test_episode_prompt_contains_runtime_context(self) -> None:
        with TemporaryDirectory(prefix="historyproject-audit-") as temporary:
            result = ResearchPromptBuilder(temporary).build("Audit Series", 2, "Audit Episode")
            prompt_path = Path(result["prompt_file"])
            prompt = prompt_path.read_text(encoding="utf-8")
            self.assertTrue(prompt_path.is_relative_to(Path(temporary)))
            self.assertIn("Audit Series", prompt)
            self.assertIn("Audit Episode", prompt)
            self.assertIn("Disputed Claims", prompt)
            self.assertEqual(prompt_path.parent.name, "Episode_02")

    def test_research_plan_references_existing_files(self) -> None:
        plan = ResearchPlanner().build_plan()
        self.assertEqual(len(plan), 7)
        self.assertEqual(len({task["filename"] for task in plan}), len(plan))
        for task in plan:
            self.assertTrue((FORGE_ROOT / "Prompts" / "Research" / task["prompt"]).is_file())
        # File existence does not establish prompt completeness; diagnostics report empties.

    def test_consolidation_is_repeatable(self) -> None:
        with TemporaryDirectory(prefix="historyproject-audit-") as temporary:
            folder = Path(temporary)
            (folder / "02_Second.md").write_text("Second audit fact", encoding="utf-8")
            (folder / "01_First.md").write_text("First audit fact", encoding="utf-8")
            consolidator = ResearchConsolidator()
            output = Path(consolidator.build(temporary))
            first = output.read_text(encoding="utf-8")
            self.assertLess(first.index("First audit fact"), first.index("Second audit fact"))
            self.assertEqual(first, Path(consolidator.build(temporary)).read_text(encoding="utf-8"))

    def test_script_template_returns_context(self) -> None:
        result = ScriptWriter().generate({"title": "Audit Series", "timeline": "1600-1700"})
        self.assertIn("Audit Series", result["script"])
        self.assertIn("1600-1700", result["script"])
        self.assertEqual(result["language"], "Hindi")


def report_observations() -> None:
    print(f"Python: {sys.version.split()[0]}", flush=True)
    print(f"Python 3.12+ requirement met: {sys.version_info >= (3, 12)}", flush=True)
    for package in ("pytest", "ollama"):
        print(f"{package} importable: {importlib.util.find_spec(package) is not None}", flush=True)
    empty_prompts = [p.name for p in sorted((FORGE_ROOT / "Prompts" / "Research").glob("*.md")) if p.stat().st_size == 0]
    print(f"Empty research prompts ({len(empty_prompts)}): {', '.join(empty_prompts)}", flush=True)
    with zipfile.ZipFile(HANDOFF_ROOT / "zip.zip") as archive:
        identical = [name for name in archive.namelist()
                     if (HANDOFF_ROOT / "instructions" / name).is_file()
                     and archive.read(name) == (HANDOFF_ROOT / "instructions" / name).read_bytes()]
        print(f"Archive entries identical to current instruction files: {len(identical)}/{len(archive.namelist())}", flush=True)
    print("Limits: no provider calls, package build, historical fact validation, or V1 acceptance test.", flush=True)


if __name__ == "__main__":
    report_observations()
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
