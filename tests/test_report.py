from contextlib import redirect_stderr, redirect_stdout
import importlib.util
from io import StringIO
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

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

    def run_report(self, *flags):
        output, errors = StringIO(), StringIO()
        with patch.object(report.sys, "argv", ["report.py", str(self.task), *flags]), \
                patch.dict(report.os.environ, {}, clear=True), redirect_stdout(output), redirect_stderr(errors):
            report.main()
        return output.getvalue(), errors.getvalue()

    def test_decisions_and_changes_share_a_stable_chronological_number(self):
        self.progress.write_text(self.progress.read_text()
            + "| 5 | decision | Approve plan |\n| 4 | accepted-risk | Accept delay |\n"
            + "| 2 | change | Revisit scope |\n| 2 | decision | Narrow scope |\n")
        def entries(page, kind):
            section = page.split(f'<section class="card" data-event="{kind}">')[1].split("</section>")[0]
            return re.findall(r'tile-badge">#(\d+)</span>.*?<p>(.*?)</p>', section)

        for extra in ("", "| 10 | decision | Finish |\n"):
            self.progress.write_text(self.progress.read_text() + extra)
            report.build(self.task)
            page = self.page()
            decisions = [("1", "Approve plan"), ("3", "Narrow scope")]
            if extra:
                decisions.append(("4", "Finish"))
            self.assertEqual(entries(page, "decision"), decisions)
            self.assertEqual(entries(page, "change"), [("2", "Revisit scope")])

    def test_review_card_explains_upcoming_review_from_the_first_stage(self):
        template = self.progress.read_text().replace("| Language | en |", "| Language | pl |")
        for stage in (1, 3, 5, 6, 8):
            with self.subTest(stage=stage):
                progress = template.replace("| 1 | active |", "| 1 | done |") if stage != 1 else template
                self.progress.write_text(progress.replace(f"| {stage} | pending |", f"| {stage} | active |"))
                report.build(self.task)
                section = self.page().split("Wyniki review</h2>")[1].split("</section>")[0]
                expected = "Po testach Kopernik i Małysz sprawdzą zmiany." if stage < 8 else "W toku. Brak zapisanych wyników review."
                self.assertIn(f'<p class="empty">{expected}', section)

    def test_polish_review_cards_publish_findings_and_current_outcomes(self):
        progress = self.progress.read_text().replace("| Language | en |", "| Language | pl |")
        # Older journals have no priority column.
        progress = progress.replace("| Status | Priority | Finding | Outcome |\n|---|---|---|---|",
                                    "| Status | Finding | Outcome |\n|---|---|---|")
        examples = [
            ("waiting", "Oczekuje na decyzję", "Duża zmiana", "Wybór zakresu"),
            ("fixed", "Naprawiono", "Błąd eksportu", "Test poprawki przeszedł"),
            ("skipped", "Pominięto", "Opis pola", "Użytkownik odroczył zmianę"),
        ]
        rows = "".join(f"| {state} | {issue} | {outcome} |\n" for state, _, issue, outcome in examples)
        self.progress.write_text(progress.replace("## Report events", rows + "\n## Report events"))
        report.build(self.task)
        section = self.page().split("Wyniki review</h2>")[1].split("</section>")[0]
        self.assertNotIn('class="empty"', section)
        for state, status, issue, outcome in examples:
            icon = report.section_icon({"waiting": "clock", "fixed": "check", "skipped": "skip"}[state])
            self.assertIn(
                f'data-status="{state}"><p><strong>{issue}</strong></p><p>{outcome}</p>'
                f'<div class="tile-verdict">{icon}{status}</div></li>', section
            )

    def test_review_priority_is_independent_of_status(self):
        examples = [("high", "High"), ("mid", "Medium"), ("low", "Low")]
        rows = "| clean | | Second pass | No remaining findings |\n"
        rows += "".join(f"| fixed | {priority} | Item | Verified |\n" for priority, _ in reversed(examples))
        progress = self.progress.read_text().replace("## Report events", rows + "\n## Report events")
        self.progress.write_text(progress)
        report.build(self.task)
        page = self.page()
        self.assertEqual(re.findall(r'<li class="tile" data-status="\w+"(?: data-priority="(\w+)")?>', page),
                         ["high", "mid", "low", ""])
        for priority, caption in examples:
            self.assertIn(
                f'data-status="fixed" data-priority="{priority}"><small><span class="tile-priority">{caption}</span></small>'
                f'<p><strong>Item</strong></p><p>Verified</p><div class="tile-verdict">{report.section_icon("check")}Fixed</div></li>', page
            )
        self.assertIn(f'<div class="tile-verdict">{report.section_icon("acceptance")}No findings</div></li>', page)
        self.progress.write_text(progress.replace("| fixed | high |", "| fixed | urgent |"))
        with self.assertRaisesRegex(ValueError, "high, mid, or low"):
            report.build(self.task)

    def test_only_public_fields_reach_the_page(self):
        self.progress.write_text(self.progress.read_text().replace(
            "| Branch and HEAD | |", "| Branch and HEAD | private-branch |"
        ) + r"| 1 | decision | Choose A \| B <example> |" + "\n")
        for title in ("Implementation plan", "Plan v2"):
            with self.subTest(title=title):
                self.plan.write_text(
                    f"# {title}\n\nRevision 2 — approved\n\n## Implementation steps\n\nprivate-code-details\n"
                    "\n## Report plan\n\n| Revision | Step |\n|---|---|\n| 2 | Verify `export()`. |\n"
                )
                report.build(self.task)
                self.assertIn("Choose A | B &lt;example&gt;", self.page())
                self.assertIn(f'<summary><h2>{report.section_icon("plan")}Plan v2</h2></summary>', self.page())
                self.assertIn("Verify <code>export()</code>.", self.page())
                self.assertNotIn("Inspect current behavior", self.page())
                self.assertNotIn("private-branch", self.page())
                self.assertNotIn("private-code-details", self.page())

    def test_polish_plan_contains_the_full_public_plan_and_localized_status(self):
        self.progress.write_text(self.progress.read_text().replace("| Language | en |", "| Language | pl |"))
        self.plan.write_text(
            "# Plan v5\n\n<!-- plan-status: approved -->\n\n## Wymagania użytkownika\n\n"
            "- Zachowaj Łódź i znaki < > &.\n\n## Ustalenia z repozytorium\n\n- Źródło: src/export.py:42.\n\n"
            "## Założenia do korekty\n\nBrak założeń.\n\n## Kroki\n\n1. Zweryfikuj eksport.\n\n"
            "## Kryteria odbioru\n\nEksport działa.\n\n## Ryzyka i otwarte decyzje\n\nBrak.\n",
            encoding="utf-8",
        )
        report.build(self.task)
        page = self.page()
        self.assertIn('<html lang="pl">', page)
        self.assertIn(
            f'<details class="card plan" id="report-plan"><summary><h2>{report.section_icon("plan")}'
            'Plan v5 <small>Zaakceptowany</small>',
            page,
        )
        for content in (
            f'<h3>{report.section_icon("requirements")}Wymagania użytkownika</h3>',
            "Zachowaj Łódź i znaki &lt; &gt; &amp;.",
            '<span class="source-note"><strong>Źródło:</strong> <code>src/export.py:42</code>.</span>',
            "Brak założeń.",
            '<ol class="items"><li>Zweryfikuj eksport.</li>',
            "Eksport działa.",
            "Ryzyka i otwarte decyzje</h3>",
        ):
            with self.subTest(content=content):
                self.assertIn(content, page)
        self.assertNotIn("plan-status:", page)

    def test_source_notes_keep_paths_symbols_and_line_numbers_together(self):
        self.plan.write_text(
            "# Plan v1\n\n<!-- plan-status: draft -->\n\n"
            "- Generator pobiera kroki. Źródło: skills/husarz-development/scripts/report.py, "
            "`read_task` (wiersz 98) i render (wiersz 159). Kolejne zdanie.\n"
            "- Źródła: skills/husarz-development/SKILL.md, wiersze 45 i 76–77."
        )
        self.progress.write_text(
            self.progress.read_text()
            + "| 1 | decision | Keep `Source: example.py`. Source: `a & b.py`, lines 1–3. |\n"
        )

        report.build(self.task)
        page = self.page()

        self.assertIn(
            'Generator pobiera kroki. <span class="source-note"><strong>Źródło:</strong> '
            '<code>skills/husarz-development/scripts/report.py</code>, '
            '<code>read_task</code> (<span class="source-lines">wiersz 98</span>) i '
            '<code>render</code> (<span class="source-lines">wiersz 159</span>).</span> Kolejne zdanie.',
            page,
        )
        self.assertIn(
            '<code>skills/husarz-development/SKILL.md</code>, '
            '<span class="source-lines">wiersze 45 i 76–77</span>',
            page,
        )
        self.assertIn(
            'Keep <code>Source: example.py</code>. <span class="source-note"><strong>Source:</strong> '
            '<code>a &amp; b.py</code>, <span class="source-lines">lines 1–3</span>.</span>',
            page,
        )

    def test_report_styles_names_and_code_in_public_text(self):
        self.progress.write_text(
            self.progress.read_text()
            .replace("Order export", "**Common**, CSV and `SMB`")
            .replace("| Goal | |", "| Goal | Inspect SocketException. |")
            + "| 1 | decision | Keep `<old> & new` for **A & B**. |\n"
        )
        self.plan.write_text(
            "# Plan v1\n\n<!-- plan-status: approved -->\n\n## Changes in **Common**\n\n"
            "Call SmbFileService.ConnectAndLoginToServer.\n\n"
            "- SMBLibrary returns false for SMB.\n\n1. Keep `bool` and InnerException.\n\n"
            "Plain sentence with <example> and an unmatched `tick."
        )

        report.build(self.task)
        page = self.page()

        for expected in (
            "<title>Common, CSV and SMB · Husarz</title>",
            '<h1 id="report-title"><strong>Common</strong>, CSV and <code>SMB</code></h1>',
            '<p class="subtitle">Inspect <code>SocketException</code>.</p>',
            "<p>Keep <code>&lt;old&gt; &amp; new</code> for <strong>A &amp; B</strong>.</p>",
            "Changes in <strong>Common</strong></h3>",
            "<p>Call <code>SmbFileService.ConnectAndLoginToServer</code>.</p>",
            "<li><code>SMBLibrary</code> returns <code>false</code> for SMB.</li>",
            "<li>Keep <code>bool</code> and <code>InnerException</code>.</li>",
            "<p>Plain sentence with &lt;example&gt; and an unmatched `tick.</p>",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, page)

    def test_plan_diagram_preserves_layout_and_literal_labels(self):
        self.plan.write_text(
            "# Plan v1\n\n<!-- plan-status: pending -->\n\n## Architecture\n\n"
            "```text\nBefore: API -> <database>\n\nAfter:  API -> queue\n"
            "                 |\n                 v\n               worker\n```\n\n"
            "## Steps\n\n1. Add the worker."
        )
        report.build(self.task)
        self.assertIn(
            '<pre class="plan-diagram">Before: API -&gt; &lt;database&gt;\n\n'
            'After:  API -&gt; queue\n                 |\n                 v\n               worker</pre></section>',
            self.page(),
        )
        self.assertIn("<li>Add the worker.</li>", self.page())

    def test_plan_image_resolves_beside_report(self):
        self.plan.write_text(
            "# Plan v1\n\n<!-- plan-status: pending -->\n\n## Architecture\n\n"
            '![Services in "East" & "West"](architecture-v1.png)\n'
        )
        with self.assertRaisesRegex(ValueError, "Missing plan image"):
            report.build(self.task)
        (self.task / "architecture-v1.png").touch()
        report.build(self.task)
        self.assertIn(
            '<img class="plan-image" src="architecture-v1.png" alt="Services in &quot;East&quot; &amp; &quot;West&quot;">',
            self.page(),
        )

    def test_expanded_plan_starts_with_summary(self):
        plan = (SKILL / "assets/plan.md").read_text().replace(
            "## TL;DR", "## TL;DR\n\n- Export `orders.csv`.\n- Keep <filters>."
        )
        self.plan.write_text(plan)
        report.build(self.task)
        page = self.page()
        _, details = page.split('<details class="card plan" id="report-plan">')
        plan_body = details.split("</summary>", 1)[1].split("</details>", 1)[0]
        self.assertTrue(plan_body.startswith(
            '<div class="plan-body"><section class="plan-section plan-tldr"><h3>TL;DR</h3>'
        ))
        summary, remaining = plan_body.split("</section>", 1)
        self.assertNotIn("plan-tldr", remaining)
        self.assertIn("User requirements</h3>", remaining)
        self.assertIn("<li>Export <code>orders.csv</code>.</li>", summary)
        self.assertIn("<li>Keep &lt;filters&gt;.</li>", summary)
        self.assertEqual(page.count("TL;DR"), 1)

    def test_revision_signal_changes_only_for_public_changes(self):
        report.build(self.task)
        signal = self.task / "report-version.js"
        before = signal.read_text()
        self.assertIn("The plan will appear when planning starts.", self.page())
        self.progress.write_text(self.progress.read_text() + "\n## Technical notes\nPrivate update.\n")
        report.build(self.task)
        self.assertEqual(signal.read_text(), before)

        plan = (SKILL / "assets/plan.md").read_text().replace("draft", "pending").replace(
            "## Assumptions to correct", "## Assumptions to correct\n\n- Keep the current filters."
        )
        self.plan.write_text(plan)
        report.build(self.task)
        self.assertNotEqual(signal.read_text(), before)
        self.assertIn("Plan v1 <small>Awaiting approval</small></h2></summary>", self.page())

        before = signal.read_text()
        plan = plan.replace("Plan v1", "Plan v2").replace("Keep the current filters.", "Export all orders.")
        self.plan.write_text(plan)
        report.build(self.task)
        self.assertNotEqual(signal.read_text(), before)
        self.assertIn("Plan v2 <small>Awaiting approval</small></h2></summary>", self.page())
        self.assertIn("Export all orders.", self.page())
        self.assertNotIn("Keep the current filters.", self.page())

    def test_startup_requests_the_browser_once_after_the_report_is_saved(self):
        def verify_saved(uri):
            self.assertEqual(uri, (self.task / "report.html").resolve().as_uri())
            self.assertIn('<h1 id="report-title">Order export</h1>', self.page())
            self.assertTrue((self.task / "report-version.js").is_file())
            return True

        with patch.object(report.webbrowser, "open", side_effect=verify_saved) as open_browser:
            self.run_report("--open-on-create")
            self.progress.write_text(
                self.progress.read_text().replace("Order export", "Daily order export")
            )
            self.run_report()
            self.run_report("--open-on-create")

        open_browser.assert_called_once()
        self.assertIn('<h1 id="report-title">Daily order export</h1>', self.page())

    def test_startup_keeps_the_report_and_link_when_opening_fails(self):
        with patch.object(report.webbrowser, "open", side_effect=PermissionError):
            output, errors = self.run_report("--open-on-create")
        self.assertEqual(output.strip(), str((self.task / "report.html").resolve()))
        self.assertIn("Could not open the report", errors)
        self.assertIn('<h1 id="report-title">Order export</h1>', self.page())

    def test_regular_checkpoint_builds_missing_report_without_opening_it(self):
        with patch.object(report.webbrowser, "open") as open_browser:
            self.run_report()
        open_browser.assert_not_called()
        self.assertIn('<h1 id="report-title">Order export</h1>', self.page())

    def test_incomplete_edit_keeps_last_valid_report(self):
        report.build(self.task)
        page = self.page()
        signal = (self.task / "report-version.js").read_text()
        self.progress.write_text(self.progress.read_text().replace("| 2 | pending |", "| 2 | active |"))
        with self.assertRaises(ValueError):
            report.build(self.task)
        self.assertEqual(self.page(), page)
        self.assertEqual((self.task / "report-version.js").read_text(), signal)

    def test_invalid_plan_status_keeps_last_valid_report_and_signal(self):
        template = (SKILL / "assets/plan.md").read_text()
        valid_status = "<!-- plan-status: draft -->"
        self.plan.write_text(template)
        report.build(self.task)
        page = self.page()
        signal_path = self.task / "report-version.js"
        signal = signal_path.read_text()

        for status in ("", "<!-- plan-statu: draft -->", "<!-- plan-status: draf -->"):
            with self.subTest(status=status):
                self.plan.write_text(template.replace(valid_status, status))
                with self.assertRaisesRegex(ValueError, "must give plan-status"):
                    report.build(self.task)
                self.assertEqual(self.page(), page)
                self.assertEqual(signal_path.read_text(), signal)

    def test_completed_and_skipped_stages_are_distinct(self):
        self.progress.write_text(
            self.progress.read_text()
            .replace("active |", "done |")
            .replace("pending |", "done |")
            .replace("| 9 | done |", "| 9 | skipped |")
        )
        report.build(self.task)

        self.assertNotIn("Task completed", self.page())
        self.assertNotIn("Gather requirements", self.page())
        self.assertEqual(self.page().count('aria-label="Completed"><svg'), 9)
        self.assertNotIn("<small>Completed</small>", self.page())
        self.assertIn('data-status="skipped"><span class="step">9</span>', self.page())
        self.assertIn("<small>Skipped</small>", self.page())
        self.assertNotIn("9/10", self.page())
        self.assertNotIn("<progress", self.page())
        self.assertNotIn('aria-current="step"', self.page())
