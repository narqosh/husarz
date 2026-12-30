from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "husarz-development" / "scripts"


class ProjectRulesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.file = self.project / ".husarz" / "rule-overrides.md"
        self.file.parent.mkdir()

    def resolve(self, *args, check=True):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "rules.py"), str(self.project), *args],
            capture_output=True, encoding="utf-8", check=check,
        )

    def test_first_run_creates_an_inactive_starter_file(self):
        self.file.parent.rmdir()
        first = self.resolve("--dotnet")
        ignore = self.project / ".gitignore"
        self.assertEqual(ignore.read_bytes(), b"/.husarz/\n")
        self.assertIn(str(self.file), first.stderr)
        self.assertTrue(self.file.read_text(encoding="utf-8").startswith("# Project rule overrides\n"))
        self.assertIn("- `CS-ASYNC` — Omit", first.stdout)
        self.assertNotIn("## Project rules", first.stdout)
        second = self.resolve("--dotnet")
        self.assertEqual(ignore.read_bytes(), b"/.husarz/\n")
        self.assertEqual(second.stdout, first.stdout)
        self.assertEqual(second.stderr, "")

    def test_existing_gitignore_preserves_content_and_ignores_only_root_husarz(self):
        subprocess.run(["git", "init", "-q"], cwd=self.project, check=True)
        subprocess.run(
            ["git", "config", "--local", "core.excludesFile", ".git/info/exclude"], cwd=self.project, check=True,
        )
        ignore = self.project / ".gitignore"
        for original in (b"build/\r\n# local", b"/.husarz/\r\n!/.husarz/"):
            with self.subTest(original=original):
                ignore.write_bytes(original)
                self.resolve()
                self.resolve()
                self.assertEqual(ignore.read_bytes(), original + b"\r\n/.husarz/\r\n")
                for path, expected in ((".husarz/rule-overrides.md", 0), (".husarz/tasks/a/report.html", 0),
                                       ("nested/.husarz/file", 1)):
                    result = subprocess.run(["git", "check-ignore", "-q", "--", path], cwd=self.project)
                    self.assertEqual(result.returncode, expected, path)

        original = b"/.husarz/\n# other rules\nbuild/\n"
        ignore.write_bytes(original)
        self.resolve()
        self.assertEqual(ignore.read_bytes(), original)

    def test_planning_reads_defaults_without_creating_project_files(self):
        self.file.parent.rmdir()
        for args in ((), ("--dotnet",)):
            planned = self.resolve("--read-only", *args)
            self.assertIn("`DOC-CURRENT`", planned.stdout)
            self.assertEqual("`CS-ASYNC`" in planned.stdout, bool(args))
            self.assertEqual("`CS-MODEL-CONSTRUCTORS`" in planned.stdout, bool(args))
            self.assertEqual(planned.stderr, "")
            self.assertEqual(list(self.project.iterdir()), [])
        self.assertEqual(self.resolve("--dotnet").stdout, planned.stdout)
        self.assertTrue(self.file.is_file())

    def test_planning_applies_and_validates_existing_overrides(self):
        for content in ("- `DOC-CURRENT` — Add an example.", "invalid"):
            with self.subTest(content=content):
                self.file.write_text(content, encoding="utf-8")
                result = self.resolve("--read-only", check=False)
                if content == "invalid":
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(f"{self.file}:1:", result.stderr)
                else:
                    self.assertEqual(result.returncode, 0)
                    self.assertIn(content, result.stdout)
                self.assertEqual(self.file.read_text(encoding="utf-8"), content)

    def test_existing_rules_file_is_preserved_byte_for_byte(self):
        for content in (b"", "# Custom\r\n- `GLOBAL-SCOPE` — off\r\n".encode("utf-8-sig"), b"invalid"):
            with self.subTest(content=content):
                self.file.write_bytes(content)
                result = self.resolve(check=False)
                self.assertEqual(result.returncode == 0, content != b"invalid")
                self.assertNotIn("Created", result.stderr)
                self.assertEqual(self.file.read_bytes(), content)

    def test_readme_task_uses_global_rules_and_dotnet_work_adds_its_own(self):
        (self.project / "App.csproj").touch()
        self.file.write_text(
            "- `DOC-CURRENT` — Include a working example.\n"
            "- `DOC-RELEASED` — off\n"
            "- `CS-ASYNC` — Append Async.\n"
            "- `NET-POLLY` — off\n"
            "- `TEAM` — Follow team conventions.\n",
            encoding="utf-8",
        )
        readme = self.resolve().stdout
        mixed = self.resolve("--dotnet").stdout
        for output in (readme, mixed):
            self.assertIn("- `DOC-CURRENT` — Include a working example.", output)
            self.assertNotIn("`DOC-RELEASED`", output)
            self.assertNotIn("`NET-POLLY`", output)
            self.assertIn("- `TEAM` — Follow team conventions.", output)
        self.assertNotIn("`CS-ASYNC`", readme)
        self.assertNotIn("`EF-LINQ`", readme)
        self.assertIn("- `CS-ASYNC` — Append Async.", mixed)
        self.assertIn("`EF-LINQ`", mixed)

    def test_clean_code_overrides_apply_across_languages_without_changing_test_scope(self):
        repository_rule = "- `GLOBAL-REPOSITORIES` — Keep state changes in the service."
        self.file.write_text(f"{repository_rule}\n- `GLOBAL-DI` — off\n", encoding="utf-8")

        for args in ((), ("--dotnet",)):
            with self.subTest(args=args):
                rules = self.resolve("--read-only", *args).stdout
                clean_code = rules.split("## Clean code rules", 1)[1].split("## ", 1)[0]
                self.assertIn(repository_rule, clean_code)
                self.assertEqual(rules.count("`GLOBAL-REPOSITORIES`"), 1)
                self.assertNotIn("`GLOBAL-DI`", rules)
                self.assertNotIn("## Project rules", rules)
                for key in (
                    "API-CLIENTS", "DRY", "RESPONSIBILITY", "COMPLEXITY", "METHOD-LENGTH", "LINE-LENGTH",
                    "LOCALITY", "SERVICE-FOLDERS", "CLASS-NAMES", "METHODS", "CALL-SITE", "CONVERSIONS", "REFACTORING",
                ):
                    self.assertIn(f"`GLOBAL-{key}`", clean_code)
                self.assertIn("`GLOBAL-CLASS-LENGTH`", clean_code)
                self.assertIn("`GLOBAL-TEST-CLASSES`", rules)
                self.assertIn("`GLOBAL-TEST-CLARITY`", rules)
                self.assertEqual("`NET-TEST-FIXTURE`" in rules, bool(args))

    def test_project_can_replace_or_disable_model_constructor_rule(self):
        rule = "`CS-MODEL-CONSTRUCTORS`"
        override = f"- {rule} — Use explicit properties for all models."
        self.file.write_text(override, encoding="utf-8")
        entries = self.resolve("--dotnet").stdout.splitlines()
        self.assertEqual([entry for entry in entries if rule in entry], [override])
        self.assertNotIn(rule, self.resolve().stdout)

        self.file.write_text(f"- {rule} — off", encoding="utf-8")
        self.assertNotIn(rule, self.resolve("--dotnet").stdout)

    def test_global_ids_are_language_neutral(self):
        for args in ((), ("--dotnet",)):
            global_rules = self.resolve(*args).stdout.split("## ", 2)[1]
            self.assertNotIn("- `NET-", global_rules)
            self.assertNotIn("- `CS-", global_rules)

    def test_dotnet_projects_get_the_entity_base_rule_with_explicit_exceptions(self):
        rule = "- `CS-ENTITY-BASE`"
        entries = [line for line in self.resolve("--dotnet").stdout.splitlines() if rule in line]

        self.assertEqual(len(entries), 1)
        self.assertIn("derive every application-owned persistent entity from `BaseGuid7EntityModel`", entries[0])
        self.assertIn("Require explicit user agreement for any exception.", entries[0])
        self.assertNotIn(rule, self.resolve().stdout)

    def test_dbcontext_rule_limits_query_access_to_dbsets_for_dotnet_only(self):
        rule = "`EF-DBCONTEXT`"
        entries = [line for line in self.resolve("--dotnet").stdout.splitlines() if rule in line]

        self.assertEqual(len(entries), 1)
        self.assertIn("`DbSet<TEntity>` properties", entries[0])
        self.assertIn("Do not add `IQueryable` fields or properties", entries[0])
        self.assertNotIn(rule, self.resolve().stdout)

    def test_test_stack_overrides_apply_only_to_dotnet_work(self):
        defaults = self.resolve("--dotnet", "--read-only").stdout
        self.assertIn("xUnit", defaults)
        self.assertIn("Shouldly", defaults)

        self.file.write_text(
            "- `NET-TEST-FRAMEWORK` — Use NUnit.\n"
            "- `NET-TEST-ASSERTIONS` — Use native assertions.\n",
            encoding="utf-8",
        )
        dotnet = self.resolve("--dotnet", "--read-only").stdout
        self.assertIn("Use NUnit.", dotnet)
        self.assertIn("Use native assertions.", dotnet)
        self.assertIn("NSubstitute", dotnet)
        self.assertNotIn("xUnit", dotnet)
        self.assertNotIn("Shouldly", dotnet)

        other = self.resolve("--read-only").stdout
        self.assertIn("`GLOBAL-TEST-DESIGN`", other)
        self.assertNotIn("NET-TEST-", other)
        self.assertNotIn("NUnit", other)

    def test_project_can_replace_disable_and_add_to_defaults(self):
        defaults = self.resolve("--dotnet").stdout
        self.assertIn("- `CS-ASYNC` — Omit", defaults)
        self.assertIn("- `NET-POLLY`", defaults)
        self.file.write_text(
            "# Project rules\n\n- `CS-ASYNC` — Append Async.\n"
            "- `NET-POLLY` — off\n- `HTTP-CLIENT` — Use the common client.\n",
            encoding="utf-8-sig",
        )
        entries = self.resolve("--dotnet").stdout.splitlines()
        self.assertEqual([e for e in entries if "`CS-ASYNC`" in e], ["- `CS-ASYNC` — Append Async."])
        self.assertFalse(any("`NET-POLLY`" in e for e in entries))
        self.assertIn("- `HTTP-CLIENT` — Use the common client.", entries)
        self.assertEqual(sum(e.startswith("- ") for e in entries), defaults.count("- `"))

    def test_invalid_project_reports_source_line_without_partial_catalog(self):
        for invalid in ("- `CS-ASYNC` — repeated", "- `UNKNOWN` — off", "- `CS-ASYNC` — ", "bad entry"):
            with self.subTest(invalid=invalid):
                self.file.write_text(f"# Rules\n- `CS-ASYNC` — Override\n{invalid}\n", encoding="utf-8")
                result = self.resolve(check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"{self.file}:3:", result.stderr)
                self.assertEqual(result.stdout, "")
