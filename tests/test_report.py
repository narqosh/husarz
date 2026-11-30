import importlib.util
from pathlib import Path
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "husarz-development"
spec = importlib.util.spec_from_file_location("report", SKILL / "scripts/report.py")
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class ReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.task = Path(tmp.name)
        self.progress = self.task / "progress.md"
        self.plan = self.task / "plan.md"
        template = (SKILL / "assets/progress.md").read_text()
        for key, value in {"Title": "Order export", "Current": "Gather requirements", "Next": "Inspect current behavior"}.items():
            template = template.replace(f"| {key} | |", f"| {key} | {value} |")
        self.progress.write_text(template)

    def page(self):
        return (self.task / "report.html").read_text()

    def test_only_public_fields_reach_the_page(self):
        self.progress.write_text(self.progress.read_text().replace(
            "| Branch and HEAD | |", "| Branch and HEAD | private-branch |"
        ) + r"| 1 | decision | Choose A \| B <example> |" + "\n")
        self.plan.write_text("# Plan\n\n## Implementation steps\n\nprivate-code-details\n")
        report.build(self.task)
        self.assertIn("Choose A | B &lt;example&gt;", self.page())
        self.assertNotIn("private-branch", self.page())
        self.assertNotIn("private-code-details", self.page())

    def test_revision_signal_changes_only_for_public_changes(self):
        report.build(self.task)
        signal = self.task / "report-version.js"
        before = signal.read_text()
        self.progress.write_text(self.progress.read_text() + "\n## Technical notes\nPrivate update.\n")
        report.build(self.task)
        self.assertEqual(signal.read_text(), before)
        self.plan.write_text((SKILL / "assets/plan.md").read_text() + "| 2 | Verify export. |\n")
        report.build(self.task)
        self.assertNotEqual(signal.read_text(), before)
        self.assertIn("Revision 2", self.page())

    def test_incomplete_edit_keeps_last_valid_report(self):
        report.build(self.task)
        page = self.page()
        signal = (self.task / "report-version.js").read_text()
        self.progress.write_text(self.progress.read_text().replace("| 2 | pending |", "| 2 | active |"))
        with self.assertRaises(ValueError):
            report.build(self.task)
        self.assertEqual(self.page(), page)
        self.assertEqual((self.task / "report-version.js").read_text(), signal)

    def test_completed_and_skipped_stages_are_distinct(self):
        self.progress.write_text(self.progress.read_text().replace("active |", "done |").replace(
            "pending |", "done |").replace("| 9 | done |", "| 9 | skipped |"))
        report.build(self.task)
        self.assertIn("Task completed", self.page())
        self.assertIn("9/10", self.page())
        self.assertNotIn('aria-current="step"', self.page())
