from contextlib import redirect_stderr, redirect_stdout
import importlib.util
from io import StringIO
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills" / "husarz-development"
spec = importlib.util.spec_from_file_location("report", SKILL / "scripts/report.py")
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)

CONCURRENT_BUILD = """
from pathlib import Path
import sys

scripts, directory, role = sys.argv[1:]
sys.path.insert(0, scripts)
import report

task = Path(directory)
if role == "watch":
    replace_file = report.replace_file

    def pause_signal(path, content):
        if path.name == "report-version.js":
            (task / "signal-paused").touch()
            sys.stdin.readline()
        replace_file(path, content)

    report.replace_file = pause_signal
    report.watch_checkpoint(task, None)
else:
    render = report.render

    def note_render(path):
        (task / "second-render").touch()
        return render(path)

    def note_lock(event, _):
        if event in ("fcntl.flock", "msvcrt.locking"):
            (task / "second-lock").touch()

    report.render = note_render
    sys.addaudithook(note_lock)
    report.build(task)
"""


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

    def start_concurrent_build(self, role):
        child = subprocess.Popen(
            [sys.executable, "-B", "-c", CONCURRENT_BUILD, str(SKILL / "scripts"), str(self.task), role],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

        def finish():
            if child.poll() is None:
                child.kill()
            child.communicate(timeout=10)

        self.addCleanup(finish)
        return child

    def wait_for_build_marker(self, child, *names):
        markers = [self.task / name for name in names]
        deadline = time.monotonic() + 10
        while not any(marker.is_file() for marker in markers):
            if child.poll() is not None:
                _, errors = child.communicate(timeout=10)
                self.fail(f"Builder exited before {names}: {errors.decode(errors='replace')}")
            if time.monotonic() >= deadline:
                self.fail(f"Builder did not reach {names}")
            time.sleep(0.01)

    def test_application_below_logo_uses_project_directory(self):
        worktree = self.task / "Orders"
        worktree.mkdir()
        (worktree / ".git").touch()
        cases = (
            (self.task / "Sales & Orders/.husarz/tasks/export", "Sales &amp; Orders"),
            (worktree / "records/export", "Orders"),
            (self.task / "Standalone", "Standalone"),
        )
        for task, expected in cases:
            with self.subTest(task=task):
                task.mkdir(parents=True)
                (task / "progress.md").write_text(self.progress.read_text())
                report.build(task)
                page = (task / "report.html").read_text()
                self.assertIn(f'<span>Husarz</span></div><p class="application">{expected}</p>', page)

    def test_decisions_and_changes_share_a_stable_chronological_number(self):
        progress = self.progress.read_text().replace("| Language | en |", "| Language | pl |")
        self.progress.write_text(
            progress + "| 2 | change | Revisit scope |\n| 4 | accepted-risk | Accept delay |\n"
            "| 2 | change | Narrow scope |\n| 5 | decision | Approve plan |\n"
        )
        expected = [
            ("change", "1", "Zmiana planu lub zakresu", "Revisit scope"),
            ("change", "2", "Zmiana planu lub zakresu", "Narrow scope"),
            ("decision", "3", "Decyzja", "Approve plan"),
        ]

        for extra in ([], [("change", "4", "Zmiana planu lub zakresu", "Handle Windows"),
                           ("decision", "5", "Decyzja", "Finish")]):
            for kind, _, _, summary in extra:
                self.progress.write_text(self.progress.read_text() + f"| 10 | {kind} | {summary} |\n")
            report.build(self.task)
            page = self.page()
            section = page.split("Podjęte decyzje</h2>")[1].split("</section>")[0]
            entries = re.findall(r'data-kind="([^\"]+)"><small>.*?#(\d+)</span> · (.*?) · .*?<p>(.*?)</p>', section)
            self.assertEqual(entries, expected + extra)
            self.assertNotIn('<section class="card" data-event="change">', page)
            risks = page.split("Zaakceptowane ryzyka</h2>")[1].split("</section>")[0]
            self.assertIn('#1</span> · Analiza ryzyk</small><p>Accept delay</p>', risks)

    def test_review_card_explains_upcoming_review_from_the_first_stage(self):
        template = self.progress.read_text().replace("| Language | en |", "| Language | pl |")
        for stage in (1, 3, 5, 6, 7, 8):
            with self.subTest(stage=stage):
                progress = template.replace("| 1 | active |", "| 1 | done |") if stage != 1 else template
                state = "waiting" if stage == 7 else "active"
                self.progress.write_text(progress.replace(f"| {stage} | pending |", f"| {stage} | {state} |"))
                report.build(self.task)
                section = self.page().split("Wyniki review</h2>")[1].split("</section>")[0]
                expected = (
                    "Kopernik i Małysz sprawdzą zmiany po testach, gdy zatwierdzisz implementację i zgodzisz się na review."
                    if stage < 8 else "W toku. Brak zapisanych wyników review."
                )
                self.assertIn(f'<p class="empty">{expected}', section)

    def test_direct_review_omits_empty_plan_and_publishes_each_outcome(self):
        progress = self.progress.read_text().replace("| 1 | active |", "| 1 | skipped |")
        for stage in range(2, 8):
            progress = progress.replace(f"| {stage} | pending |", f"| {stage} | skipped |")
        progress = progress.replace("| 8 | pending |", "| 8 | active |")
        self.progress.write_text(progress)
        report.build(self.task)
        page = self.page()
        self.assertNotIn('id="plan"', page)
        stages = page.split('<ol class="stages"', 1)[1].split("</ol>", 1)[0]
        self.assertEqual(
            re.findall(r'<li data-status="(\w+)"', stages), ["skipped"] * 7 + ["active", "pending", "pending"]
        )
        self.assertIn("In progress. No review results recorded.", page)

        for corrections, status, outcome in (
            ("done", "fixed", "Verified export retries after the fix."),
            ("skipped", "open", "Report the retry issue to the user."),
        ):
            with self.subTest(corrections=corrections):
                completed = progress.replace("| 8 | active |", "| 8 | done |")
                completed = completed.replace("| 9 | pending |", f"| 9 | {corrections} |")
                completed = completed.replace("| 10 | pending |", f"| 10 | {corrections} |")
                completed = completed.replace(
                    "## Report events",
                    f"| {status} | mid | kopernik | Export retries are missing. | {outcome} |\n\n## Report events",
                )
                self.progress.write_text(completed)
                report.build(self.task)
                page = self.page()
                self.assertNotIn('id="plan"', page)
                stages = page.split('<ol class="stages"', 1)[1].split("</ol>", 1)[0]
                self.assertEqual(
                    re.findall(r'<li data-status="(\w+)"', stages), ["skipped"] * 7 + ["done", corrections, corrections]
                )
                self.assertIn(f'data-status="{status}" data-priority="mid"', page)
                self.assertIn(outcome, page)

    def test_polish_review_cards_publish_findings_and_current_outcomes(self):
        progress = self.progress.read_text().replace("| Language | en |", "| Language | pl |")
        # Older journals have no priority column.
        progress = progress.replace("| Status | Priority | Reviewers | Finding | Outcome |\n|---|---|---|---|---|",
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
        # Older ranked records omit a reviewer field and may lack unambiguous attribution.
        rows = "| clean | | Second pass | No remaining findings |\n"
        rows += "".join(f"| fixed | {priority} | Item | Verified |\n" for priority, _ in reversed(examples))
        progress = self.progress.read_text().replace(
            "| Status | Priority | Reviewers | Finding | Outcome |\n|---|---|---|---|---|",
            "| Status | Priority | Finding | Outcome |\n|---|---|---|---|",
        ).replace("## Report events", rows + "\n## Report events")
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

    def test_explicit_and_unambiguous_legacy_review_authors_get_offline_portraits(self):
        progress = self.progress.read_text()
        for legacy, review_rows in (
            (False, "| fixed | mid | kopernik | One author | Verified |\n"
                    "| fixed | high | kopernik, malysz | Both authors | Verified |\n"),
            (True, "| fixed | mid | **Kopernik**: One author | Verified |\n"
                   "| fixed | high | Kopernik i Małysz: Both authors | Verified |\n"
                   "| fixed | low | Małysz later retested the finding | Verified |\n"),
        ):
            with self.subTest(legacy=legacy):
                journal = progress.replace("## Report events", review_rows + "\n## Report events")
                if legacy:
                    journal = journal.replace(
                        "| Status | Priority | Reviewers | Finding | Outcome |\n|---|---|---|---|---|",
                        "| Status | Priority | Finding | Outcome |\n|---|---|---|---|",
                    )
                self.progress.write_text(journal)
                report.build(self.task)
                findings = self.page().split('data-event="review">')[1].split("</section>")[0]
                authors = [re.findall(r'src="data:image/jpeg;base64,[A-Za-z0-9+/=]+" alt="([^"]+)"', tile)
                           for tile in re.findall(r'<li class="tile".*?</li>', findings)]
                self.assertEqual(authors, [["Kopernik", "Małysz"], ["Kopernik"]] + ([[]] if legacy else []))

        for authors in ("", "unknown", "Kopernik", "kopernik, kopernik"):
            with self.subTest(authors=authors), self.assertRaisesRegex(ValueError, "requires kopernik, malysz"):
                self.progress.write_text(progress.replace(
                    "## Report events", f"| fixed | mid | {authors} | Finding | Verified |\n\n## Report events"
                ))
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
                self.assertIn(
                    f'<summary><h3>{report.section_icon("plan")}Plan v2 <small>Approved</small></h3></summary>',
                    self.page(),
                )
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
        self.assertIn('<h2 class="plan-history-heading">Historia planów</h2>', page)
        self.assertIn(
            f'<details class="card plan" id="plan-v5" open><summary><h3>{report.section_icon("plan")}'
            'Plan v5 <small>Zaakceptowany</small>',
            page,
        )
        for content in (
            f'<h4>{report.section_icon("requirements")}Wymagania użytkownika</h4>',
            "Zachowaj Łódź i znaki &lt; &gt; &amp;.",
            '<span class="source-note"><strong>Źródło:</strong> <code>src/export.py:42</code>.</span>',
            "Brak założeń.",
            '<ol class="items"><li>Zweryfikuj eksport.</li>',
            "Eksport działa.",
            "Ryzyka i otwarte decyzje</h4>",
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
            "Changes in <strong>Common</strong></h4>",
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

    def test_plans_link_only_to_their_own_saved_rules(self):
        template = (SKILL / "assets/plan.md").read_text()
        for version in (1, 2):
            plan = self.task / f"plan-v{version}.md"
            rules = self.task / f"rules-v{version}.md"
            plan.write_text(template.replace("v1", f"v{version}").replace("Project rules", "Reguły & testy"))
            with self.assertRaisesRegex(ValueError, f"Missing plan rules: {rules.name}"):
                report.build(self.task)
            rules.write_text(f"Frozen rule text for v{version}")

        report.build(self.task)
        page = self.page()
        self.assertNotIn("Frozen rule text", page)
        for version in (1, 2):
            card = page.split(f'id="plan-v{version}"', 1)[1].split("</details>", 1)[0]
            self.assertIn(f'<a href="rules-v{version}.md">Reguły &amp; testy</a>', card)

        plan.write_text(plan.read_text().replace("rules-v2.md", "rules-v1.md"))
        with self.assertRaisesRegex(ValueError, "Plan v2 must link to rules-v2.md"):
            report.build(self.task)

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
        (self.task / "rules-v1.md").touch()
        plan = (SKILL / "assets/plan.md").read_text().replace(
            "## TL;DR", "## TL;DR\n\n- Export `orders.csv`.\n- Keep <filters>."
        )
        self.plan.write_text(plan)
        report.build(self.task)
        page = self.page()
        _, details = page.split('<details class="card plan" id="plan-v1" open>')
        plan_body = details.split("</summary>", 1)[1].split("</details>", 1)[0]
        self.assertTrue(plan_body.startswith(
            '<div class="plan-body"><section class="plan-section plan-tldr"><h4>TL;DR</h4>'
        ))
        summary, remaining = plan_body.split("</section>", 1)
        self.assertNotIn("plan-tldr", remaining)
        self.assertIn("User requirements</h4>", remaining)
        self.assertIn("<li>Export <code>orders.csv</code>.</li>", summary)
        self.assertIn("<li>Keep &lt;filters&gt;.</li>", summary)
        self.assertEqual(page.count("TL;DR"), 1)

    def test_revision_signal_changes_only_for_public_changes(self):
        signal = self.task / "report-version.js"
        with patch.object(report.time, "time", return_value=0) as clock:
            report.build(self.task)
            before = self.page(), signal.read_text()
            self.assertIn('datetime="1970-01-01T00:00:00+00:00"', self.page())
            self.assertIn("The plan will appear when planning starts.", self.page())

            clock.return_value = 3600
            self.progress.write_text(self.progress.read_text() + "\n## Technical notes\nPrivate update.\n")
            report.build(self.task)
            self.assertEqual((self.page(), signal.read_text()), before)

            signal.unlink()
            report.build(self.task)
            self.assertEqual((self.page(), signal.read_text()), before)

            plan = self.task / "plan-v1.md"
            plan.write_text("# Plan v1\n\n<!-- plan-status: pending -->\n\nKeep the current filters.\n")
            report.build(self.task)
            self.assertNotEqual(signal.read_text(), before[1])
            self.assertIn('datetime="1970-01-01T01:00:00+00:00"', self.page())
            self.assertIn("Plan v1 <small>Awaiting approval</small></h3></summary>", self.page())

    def test_build_repairs_page_when_signal_write_fails_and_inputs_revert(self):
        original = self.progress.read_text()
        signal = self.task / "report-version.js"
        replace_file = report.replace_file

        def fail_signal(path, content):
            if path == signal:
                raise OSError("signal write failed")
            replace_file(path, content)

        with patch.object(report.time, "time", return_value=0) as clock:
            report.build(self.task)
            original_signal = signal.read_text()
            self.progress.write_text(original.replace("Order export", "Daily order export"))
            clock.return_value = 3600
            with patch.object(report, "replace_file", side_effect=fail_signal), self.assertRaises(OSError):
                report.build(self.task)
            self.assertIn('<h1 id="report-title">Daily order export</h1>', self.page())
            self.assertEqual(signal.read_text(), original_signal)

            self.progress.write_text(original)
            clock.return_value = 7200
            report.build(self.task)
            self.assertIn('<h1 id="report-title">Order export</h1>', self.page())
            self.assertIn('datetime="1970-01-01T02:00:00+00:00"', self.page())
            self.assertEqual(signal.read_text(), original_signal)

    def test_watch_and_one_shot_serialize_overlapping_publications(self):
        report.build(self.task)
        original = self.progress.read_text()
        signal = self.task / "report-version.js"
        original_signal = signal.read_text()
        self.progress.write_text(original.replace("Order export", "Daily order export"))
        watcher = self.start_concurrent_build("watch")
        self.wait_for_build_marker(watcher, "signal-paused")
        self.assertIn('<h1 id="report-title">Daily order export</h1>', self.page())
        self.assertEqual(signal.read_text(), original_signal)

        self.progress.write_text(original)
        checkpoint = self.start_concurrent_build("checkpoint")
        self.wait_for_build_marker(checkpoint, "second-lock", "second-render")
        self.assertTrue((self.task / "second-lock").is_file())
        self.assertFalse((self.task / "second-render").is_file())

        _, errors = watcher.communicate(input=b"publish\n", timeout=10)
        self.assertEqual(watcher.returncode, 0, errors.decode(errors="replace"))
        _, errors = checkpoint.communicate(timeout=10)
        self.assertEqual(checkpoint.returncode, 0, errors.decode(errors="replace"))
        self.assertIn('<h1 id="report-title">Order export</h1>', self.page())
        self.assertEqual(signal.read_text(), original_signal)

    def test_watcher_repairs_interrupted_publication_after_process_exit(self):
        previous, _ = report.watch_checkpoint(self.task, None)
        original = self.progress.read_text()
        signal = self.task / "report-version.js"
        original_signal = signal.read_text()
        self.progress.write_text(original.replace("Order export", "Daily order export"))
        publisher = self.start_concurrent_build("watch")
        self.wait_for_build_marker(publisher, "signal-paused")
        self.assertIn('<h1 id="report-title">Daily order export</h1>', self.page())
        publisher.kill()
        publisher.communicate(timeout=10)
        self.progress.write_text(original)

        current, creating = report.watch_checkpoint(self.task, previous)
        self.assertFalse(creating)
        self.assertIn('<h1 id="report-title">Order export</h1>', self.page())
        self.assertEqual(signal.read_text(), original_signal)
        self.assertEqual(report.watch_checkpoint(self.task, current), (current, None))

    def test_plan_history_preserves_independent_versions_and_orders_them_numerically(self):
        self.plan.write_text("# Plan v1\n\n<!-- plan-status: approved -->\n\nPublic version one.\n")
        report.build(self.task)
        self.assertEqual(self.page().count('id="plan-v1"'), 1)
        self.assertIn('id="plan-v1" open', self.page())

        for version, status, content in ((10, "draft", "Public version ten."), (2, "pending", "Public version two.")):
            (self.task / f"plan-v{version}.md").write_text(
                f"# Plan v{version}\n\n<!-- plan-status: {status} -->\n\n{content}\n"
            )
        report.build(self.task)
        page = self.page()
        self.assertIn('<div class="plan-history" id="plan">', page)
        self.assertEqual(page.count('<h2 class="plan-history-heading">Plan history</h2>'), 1)
        cards = re.findall(r'<details class="card plan" id="plan-v(\d+)"( open)?>(.*?)</details>', page)
        self.assertEqual([(version, opened) for version, opened, _ in cards], [("1", ""), ("2", ""), ("10", " open")])
        for (_, _, card), (status, content) in zip(
            cards, (("Approved", "one"), ("Awaiting approval", "two"), ("Draft", "ten"))
        ):
            self.assertIn(f"<small>{status}</small>", card)
            self.assertIn(f"Public version {content}.", card)

        (self.task / "plan-v1.md").write_text("# Plan v1\n\n<!-- plan-status: approved -->\n\nExplicit version one.\n")
        self.progress.write_text(self.progress.read_text().replace("| 3 | pending |", "| 3 | skipped |"))
        report.build(self.task)
        self.assertEqual(self.page().count('id="plan-v1"'), 1)
        self.assertIn("Explicit version one.", self.page())
        self.assertNotIn("Public version one.", self.page())

    def test_watch_retains_a_valid_report_and_reloads_when_a_new_plan_is_ready(self):
        plan = self.task / "plan-v3.md"
        later = self.task / "plan-v10.md"
        plan.write_text("# Plan v3\n\n<!-- plan-status: approved -->\n\nBefore watch.\n")
        signal = self.task / "report-version.js"
        ticks = 0
        previous = None

        def edit_plan(_):
            nonlocal ticks, previous
            ticks += 1
            if ticks == 1:
                self.assertIn("Before watch.", self.page())
                plan.write_text(plan.read_text().replace("Before watch.", "During watch."))
            elif ticks == 2:
                self.assertIn("During watch.", self.page())
                previous = self.page(), signal.read_text()
                later.write_text("# Plan v9\n\n<!-- plan-status: draft -->\n\nNew plan.\n")
            elif ticks == 3:
                self.assertEqual((self.page(), signal.read_text()), previous)
                later.write_text(later.read_text().replace("v9", "v10"))
            else:
                self.assertIn('id="plan-v10" open', self.page())
                self.assertIn("During watch.", self.page())
                raise KeyboardInterrupt

        with patch.object(report.time, "sleep", side_effect=edit_plan), self.assertRaises(KeyboardInterrupt):
            self.run_report("--watch")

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
        (self.task / "rules-v1.md").touch()
        template = (SKILL / "assets/plan.md").read_text().replace("## TL;DR", "## TL;DR\n\nExport orders.")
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

    def test_heading_only_numbered_plan_keeps_last_valid_report_and_signal(self):
        plan = self.task / "plan-v1.md"
        header = "# Plan v1\n\n<!-- plan-status: draft -->\n\n"
        plan.write_text(header + "## TL;DR\n\nExport orders.\n")
        report.build(self.task)
        signal = self.task / "report-version.js"
        previous = self.page(), signal.read_text()

        for body in ("", "## TL;DR\n", "## TL;DR\n\n## User requirements\n\n## Steps and verification\n"):
            with self.subTest(body=body):
                plan.write_text(header + body)
                with self.assertRaisesRegex(ValueError, "must contain public plan content"):
                    report.build(self.task)
                self.assertEqual((self.page(), signal.read_text()), previous)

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
