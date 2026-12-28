import contextlib
import errno
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import husarz_addons
import husarz_installer
from husarz_installer import INSTALLER, LAUNCHER, PROFILES, SKILLS, Installation


ROOT = Path(__file__).resolve().parents[1]


class InstallationTest(unittest.TestCase):
    def setUp(self):
        prefix = "husarz test ! (paths) " if os.name == "nt" else "husarz test "
        temp = tempfile.TemporaryDirectory(prefix=prefix)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "user home"
        self.home.mkdir()
        self.codex = self.home / "Codex config"
        self.bin = self.home / ".local" / "bin"
        self.project = self.root / "other project"
        self.project.mkdir()
        self.repo = self.root / "Husarz clone"
        self.origin = self.root / "origin"
        self.origin.mkdir()
        self.env = dict(
            os.environ,
            HOME=str(self.home),
            USERPROFILE=str(self.home),
            CODEX_HOME=str(self.codex),
            PATH=str(self.bin) + os.pathsep + os.environ["PATH"],
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            PYTHONUTF8="1",
        )
        self.git(self.origin, "init", "-b", "main")
        for name in ("husarz", "husarz.cmd", INSTALLER, "husarz_addons.py", ".gitignore"):
            shutil.copy2(ROOT / name, self.origin / name)
        shutil.copytree(
            ROOT / "skills", self.origin / "skills", ignore=shutil.ignore_patterns("__pycache__", ".DS_Store")
        )
        shutil.copytree(ROOT / "agents", self.origin / "agents")
        self.commit(self.origin)
        self.git(self.root, "clone", "--no-local", str(self.origin), str(self.repo))

    def git(self, cwd, *args):
        return subprocess.run(
            ["git", "-C", str(cwd), *args],
            env=self.env,
            capture_output=True,
            encoding="utf-8",
            check=True,
        ).stdout.strip()

    def commit(self, repo):
        self.git(repo, "add", ".")
        self.git(
            repo,
            "-c", "user.name=Husarz test",
            "-c", "user.email=husarz@example.invalid",
            "commit", "-m", "Fixture"
        )

    def husarz(self, command, cwd=None, check=True):
        from_clone = command == "install" or cwd == self.repo
        if os.name == "nt":
            launcher = ".\\husarz.cmd" if from_clone else "husarz"
            shell = Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"
            args = [str(shell), "/d", "/c", launcher, command]
        else:
            launcher = "./husarz" if from_clone else "husarz"
            args = [launcher, command]
        result = subprocess.run(
            args,
            cwd=cwd or (self.repo if command == "install" else self.project),
            env=self.env,
            capture_output=True,
            encoding="utf-8",
            stdin=subprocess.DEVNULL,
        )
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def skill(self, name):
        return self.home / ".agents" / "skills" / name

    def test_update_relinquishes_ownership_of_previously_bundled_skills(self):
        self.husarz("install")
        standalone_skills = [self.skill(name) for name in ("dotnet-implementation", "unit-test-writer")]
        state = self.home / ".local" / "state" / "husarz" / "install.json"
        data = json.loads(state.read_text(encoding="utf-8"))
        for standalone in standalone_skills:
            standalone.mkdir()
            entry = standalone / "SKILL.md"
            entry.write_text("Previously bundled skill", encoding="utf-8")
            previous = husarz_installer.fingerprint(standalone)
            for records in (data["files"], data["pending"]):
                records[str(standalone)] = previous
            entry.write_text("Personal instructions", encoding="utf-8")
        state.write_text(json.dumps(data), encoding="utf-8")

        self.husarz("update")
        self.husarz("update")
        data = json.loads(state.read_text(encoding="utf-8"))
        for records in (data["files"], data["pending"]):
            for standalone in standalone_skills:
                self.assertNotIn(str(standalone), records)
        self.husarz("uninstall")
        for standalone in standalone_skills:
            self.assertEqual((standalone / "SKILL.md").read_text(encoding="utf-8"), "Personal instructions")

    def test_update_adds_bundled_skills_and_resolves_installed_references(self):
        released_skills = {
            "husarz-development", "clean-code-separations", "test-case-designer", "verify-simplify-unit-tests"
        }
        new_skills = {
            "husarz-fix", "husarz-review-with-fixes", "husarz-review-without-fixes", "husarz-clean-code",
            "simple-documentation",
        }
        with patch.dict(os.environ, self.env), patch.object(husarz_installer, "SKILLS", tuple(sorted(released_skills))):
            installation = Installation()
            with installation.lock():
                installation.core(self.repo)
        installed_skills = self.skill("husarz-development").parent
        self.assertEqual({entry.parent.name for entry in installed_skills.glob("*/SKILL.md")}, released_skills)

        self.husarz("update")

        self.assertEqual(
            {entry.parent.name for entry in installed_skills.glob("*/SKILL.md")},
            released_skills | new_skills,
        )
        for name in new_skills:
            directory = self.skill(name)
            instructions = (directory / "SKILL.md").read_text(encoding="utf-8")
            links = re.findall(r"\]\(((?:\.\.|references)/[^)\s]+)\)", instructions)
            self.assertTrue(links, name)
            for link in links:
                with self.subTest(skill=name, link=link):
                    self.assertTrue((directory / link.split("#", 1)[0]).is_file())

    def test_uninstall_keeps_skills_in_clone_until_explicit_reinstall(self):
        self.husarz("install")
        personal = self.skill("personal-skill")
        personal.mkdir()
        (personal / "SKILL.md").write_text("Personal skill", encoding="utf-8")

        self.husarz("uninstall")
        self.husarz("uninstall")
        self.husarz("update")

        for name in SKILLS:
            self.assertFalse(self.skill(name).exists(), name)
            self.assertTrue((self.repo / "skills" / name / "SKILL.md").is_file(), name)
        for profile in PROFILES:
            self.assertTrue((self.codex / "agents" / f"husarz_{profile}.toml").is_file(), profile)
        self.assertEqual(self.git(self.repo, "status", "--porcelain"), "")
        self.assertEqual((personal / "SKILL.md").read_text(encoding="utf-8"), "Personal skill")

        self.husarz("install")
        self.assertTrue(all((self.skill(name) / "SKILL.md").is_file() for name in SKILLS))

    def test_uninstall_preserves_modified_skills_before_removing_anything(self):
        self.husarz("install")
        modified = self.skill(SKILLS[-1]) / "SKILL.md"
        modified.write_text("Personal edit", encoding="utf-8")

        result = self.husarz("uninstall", check=False)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(modified.parent), result.stderr)
        self.assertEqual(modified.read_text(encoding="utf-8"), "Personal edit")
        self.assertTrue(all(self.skill(name).is_dir() for name in SKILLS))

        modified.parent.rename(self.project / "customized skill")
        self.husarz("uninstall")
        self.assertTrue(all(not self.skill(name).exists() for name in SKILLS))

    def test_uninstall_resumes_after_partial_directory_removal(self):
        self.husarz("install")
        real_rmtree = shutil.rmtree

        def partial_removal(path, *args, **kwargs):
            directory = Path(path)
            if directory.name.startswith(".husarz-uninstall-"):
                (directory / SKILLS[0] / "SKILL.md").unlink()
                raise OSError("Fixture deletion interrupted")
            return real_rmtree(path, *args, **kwargs)

        with patch.dict(os.environ, self.env):
            with patch("husarz_installer.shutil.rmtree", side_effect=partial_removal):
                with self.assertRaisesRegex(OSError, "Fixture deletion interrupted"):
                    Installation().uninstall(self.repo)

        self.husarz("uninstall")
        self.assertEqual(list(self.skill(SKILLS[0]).parent.iterdir()), [])
        self.assertEqual(self.git(self.repo, "status", "--porcelain"), "")

    @unittest.skipIf(os.name == "nt", "Legacy installations used Unix symlinks")
    def test_uninstall_from_clone_unlinks_legacy_skill_and_preserves_personal_skills(self):
        legacy = self.skill(SKILLS[0])
        legacy.parent.mkdir(parents=True)
        source = self.repo / "skills" / legacy.name
        legacy.symlink_to(source)
        personal = self.skill(SKILLS[1])
        personal.symlink_to(self.project)
        standalone = self.skill("dotnet-implementation")
        independent = self.project / "personal-dotnet"
        independent.mkdir()
        (independent / "SKILL.md").write_text("Personal skill", encoding="utf-8")
        standalone.symlink_to(independent)

        self.husarz("uninstall", cwd=self.repo)
        self.husarz("uninstall", cwd=self.repo)

        self.assertFalse(legacy.is_symlink())
        self.assertTrue((source / "SKILL.md").is_file())
        self.assertEqual(personal.resolve(), self.project)
        self.assertTrue(standalone.is_symlink())
        self.assertTrue((standalone / "SKILL.md").is_file())

    def test_install_repair_and_update_from_another_project(self):
        hooks = self.codex / "hooks.json"
        hooks.parent.mkdir()
        hooks.write_text("Personal hook configuration", encoding="utf-8")
        result = self.husarz("install")
        self.assertIn("Husarz skills and profiles installed.", result.stdout)
        self.assertIn("https://github.com/JuliusBrussee/caveman", result.stdout)
        self.assertNotIn("Press any key", result.stdout)
        for name in SKILLS:
            self.assertTrue((self.skill(name) / "SKILL.md").is_file(), name)
            self.assertFalse(self.skill(name).is_symlink(), name)
        self.assertFalse(self.skill("dotnet-implementation").exists())
        self.assertFalse(self.skill("unit-test-writer").exists())
        shared = Path("references") / "dotnet-rules.md"
        upstream = self.origin / "skills" / "husarz-development" / shared
        installed = self.skill("husarz-development") / shared
        self.assertEqual(installed.read_bytes(), upstream.read_bytes())
        command = [sys.executable, str(self.skill("husarz-development") / "scripts" / "rules.py"), ".", "--dotnet"]
        result = subprocess.run(command, cwd=self.project, capture_output=True, encoding="utf-8", check=True)
        self.assertIn("- `CS-ASYNC`", result.stdout)
        self.assertIn("- `NET-POLLY`", result.stdout)
        self.assertIn("- `GLOBAL-COMPLEXITY`", result.stdout)
        self.assertIn("- `DOC-CURRENT`", result.stdout)
        for name in PROFILES:
            self.assertTrue((self.codex / "agents" / f"husarz_{name}.toml").is_file(), name)
        self.assertTrue((self.bin / LAUNCHER).exists())
        self.assertTrue((self.bin / INSTALLER).is_file())

        updated = "Fixture update\n"
        upstream.write_text("- `NEW` — Updated upstream rule.\n", encoding="utf-8")
        (self.origin / "skills" / SKILLS[0] / "SKILL.md").write_text(updated, encoding="utf-8")
        profile = "husarz_kubica.toml"
        (self.origin / "agents" / profile).write_text('name = "updated"\n', encoding="utf-8")
        self.commit(self.origin)
        other_codex = self.home / "other Codex config"
        with patch.dict(self.env, {"CODEX_HOME": str(other_codex)}):
            result = self.husarz("update")
        self.assertIn("Husarz updated.", result.stdout)
        self.assertNotIn("optional add-ons", result.stdout)
        self.assertFalse(other_codex.exists())
        self.assertEqual(self.git(self.repo, "rev-parse", "HEAD"), self.git(self.origin, "rev-parse", "HEAD"))
        self.assertEqual((self.skill(SKILLS[0]) / "SKILL.md").read_text(encoding="utf-8"), updated)
        self.assertEqual(installed.read_bytes(), upstream.read_bytes())
        self.assertEqual((self.codex / "agents" / profile).read_text(encoding="utf-8"), 'name = "updated"\n')
        self.assertEqual(hooks.read_text(encoding="utf-8"), "Personal hook configuration")
        self.assertEqual(self.husarz("update").returncode, 0)

        moved = self.root / "moved clone"
        self.repo.rename(moved)
        self.assertNotEqual(self.husarz("update", check=False).returncode, 0)
        self.husarz("install", cwd=moved)
        self.husarz("update")

    @unittest.skipIf(os.name == "nt", "macOS launcher permissions")
    def test_repair_restores_executable_launcher(self):
        self.husarz("install")
        (self.bin / LAUNCHER).chmod(0o644)
        self.husarz("install")
        self.husarz("update")

    @unittest.skipIf(os.name == "nt", "Windows does not support paths ending in a space")
    def test_install_and_update_from_a_clone_with_a_trailing_space(self):
        self.repo = self.repo.rename(self.root / "Husarz clone ")
        self.husarz("install")
        self.husarz("update")

    @unittest.skipUnless(os.name == "nt", "Windows process environment")
    def test_windows_ignores_tools_in_caller_directory(self):
        self.husarz("install")
        relative = self.project / "relative tools"
        relative.mkdir()
        for directory in (self.project, relative):
            for name in ("py.exe", "python.exe", "where.exe", "cmd.exe", "git.exe"):
                (directory / name).write_bytes(b"Invalid executable")
        search_path = os.pathsep.join((".", "relative tools", self.env["PATH"]))
        with patch.dict(self.env, {"PATH": search_path}):
            self.husarz("update")

    @unittest.skipUnless(os.name == "nt", "Windows batch launcher")
    def test_windows_launcher_refresh_restores_the_caller_directory_and_status(self):
        launcher = self.origin / LAUNCHER
        updated = launcher.read_bytes()
        head, newline, body = updated.partition(b"\n")
        previous = head + newline + b"rem Previous version padding.\r\n" * 100 + body
        launcher.write_bytes(previous)
        self.commit(self.origin)
        self.git(self.repo, "pull", "--ff-only")
        self.husarz("install")
        self.assertEqual((self.bin / LAUNCHER).read_bytes(), previous)

        launcher.write_bytes(updated)
        self.commit(self.origin)
        driver = self.project / "invoke-update.cmd"
        driver.write_text(
            "@echo off\n"
            "setlocal EnableDelayedExpansion\n"
            "call husarz.cmd update\n"
            'set "HUSARZ_RESULT=!errorlevel!"\n'
            "cd\n"
            "exit /b !HUSARZ_RESULT!\n",
            encoding="ascii",
        )
        shell = Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"
        command = [str(shell), "/d", "/c", ".\\invoke-update.cmd"]

        result = subprocess.run(command, cwd=self.project, env=self.env, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], str(self.project))
        self.assertEqual((self.bin / LAUNCHER).read_bytes(), updated)

        self.repo.rename(self.root / "moved clone")
        result = subprocess.run(command, cwd=self.project, env=self.env, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], str(self.project))

    @unittest.skipUnless(os.name == "nt", "Windows redirected output")
    def test_windows_redirected_output_without_utf8_mode(self):
        with patch.dict(self.env, {"PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"}):
            result = self.husarz("install")
            self.assertIn("Husarz skills and profiles installed.", result.stdout)
            self.assertNotIn("Press any key", result.stdout)
            self.repo.rename(self.root / "moved clone")
            result = subprocess.run(
                [sys.executable, str(self.bin / INSTALLER), "update"],
                cwd=self.project,
                env=self.env,
                capture_output=True,
                encoding="utf-8",
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Run install from the root of the clone.", result.stderr)

    def test_existing_targets_and_local_edits_are_preserved(self):
        alternate = self.codex / "skills" / SKILLS[0]
        alternate.mkdir(parents=True)
        (alternate / "SKILL.md").write_text("Personal skill", encoding="utf-8")
        result = self.husarz("install", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Conflict with existing skill", result.stderr)
        self.assertFalse(self.bin.exists())
        self.assertEqual((alternate / "SKILL.md").read_text(encoding="utf-8"), "Personal skill")
        shutil.rmtree(alternate)

        self.husarz("install")
        modified = self.skill(SKILLS[0]) / "SKILL.md"
        modified.write_text("Personal edit", encoding="utf-8")
        result = self.husarz("update", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Conflict with existing or modified file", result.stderr)
        self.assertEqual(modified.read_text(encoding="utf-8"), "Personal edit")

    def test_fetch_failure_and_dirty_checkout_keep_local_state(self):
        self.husarz("install")
        revision = self.git(self.repo, "rev-parse", "HEAD")
        original = (self.skill(SKILLS[0]) / "SKILL.md").read_bytes()
        local = self.repo / "local work.txt"
        local.write_text("Work in progress", encoding="utf-8")
        result = self.husarz("update", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("local changes", result.stderr)
        self.assertEqual(local.read_text(encoding="utf-8"), "Work in progress")
        local.unlink()

        self.git(self.repo, "remote", "set-url", "origin", str(self.root / "missing remote"))
        self.assertNotEqual(self.husarz("update", check=False).returncode, 0)
        self.assertEqual(self.git(self.repo, "rev-parse", "HEAD"), revision)
        self.assertEqual((self.skill(SKILLS[0]) / "SKILL.md").read_bytes(), original)

    def test_diverged_branch_preserves_local_commit(self):
        self.husarz("install")
        (self.repo / "local.txt").write_text("Local", encoding="utf-8")
        (self.origin / "upstream.txt").write_text("Upstream", encoding="utf-8")
        self.commit(self.repo)
        self.commit(self.origin)
        revision = self.git(self.repo, "rev-parse", "HEAD")

        result = self.husarz("update", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fast-forward", result.stderr)
        self.assertEqual(self.git(self.repo, "rev-parse", "HEAD"), revision)

    def test_restart_after_partial_refresh(self):
        self.husarz("install")
        for skill in SKILLS[:2]:
            (self.repo / "skills" / skill / "SKILL.md").write_text("Replacement", encoding="utf-8")
        real_replace = husarz_installer.replace_payload

        def partial_refresh(target, *args):
            if target.name == SKILLS[1]:
                raise OSError("Fixture copy error")
            real_replace(target, *args)

        with patch.dict(os.environ, self.env):
            installation = Installation()
            with patch("husarz_installer.replace_payload", side_effect=partial_refresh):
                with self.assertRaisesRegex(OSError, "Fixture copy error"):
                    installation.core(self.repo)
        self.assertEqual((self.skill(SKILLS[0]) / "SKILL.md").read_text(encoding="utf-8"), "Replacement")
        self.husarz("install")
        self.assertEqual((self.skill(SKILLS[1]) / "SKILL.md").read_text(encoding="utf-8"), "Replacement")


class WindowsErrorTest(unittest.TestCase):
    def test_system_errors_use_english_and_keep_both_paths_and_the_error_code(self):
        error = OSError(errno.EACCES, "Odmowa dostępu", "source file")
        error.filename2 = "destination file"
        error.winerror = 5

        self.assertEqual(
            husarz_installer.windows_error(error),
            'Permission denied (Windows error 5) for "source file" to "destination file"',
        )


class AddonsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="husarz addons ")
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        with patch.object(Path, "home", return_value=home):
            self.installation = Installation(codex_home=home / "Codex config")

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Fixture", encoding="utf-8")
        return path

    def recommend(self, *, program=None, stdin_tty=True, stdout_tty=True):
        out = io.StringIO()
        find_tool = Mock(return_value=program)

        def terminal(stream):
            return stdin_tty if stream is sys.stdin else stdout_tty

        with contextlib.redirect_stdout(out), patch("husarz_addons.is_terminal", side_effect=terminal):
            with patch("husarz_addons.wait_for_key") as wait:
                husarz_addons.recommend(self.installation, find_tool)
        find_tool.assert_called_once_with("rtk")
        return out.getvalue(), wait.call_count

    def test_present_addons_produce_no_message_or_wait(self):
        self.write(self.installation.skills / "caveman" / "SKILL.md")
        self.assertEqual(self.recommend(program="rtk"), ("", 0))

    def test_local_rtk_leaves_only_the_missing_caveman_link(self):
        name = "rtk.exe" if os.name == "nt" else "rtk"
        self.write(self.installation.bin / name).chmod(0o755)

        output, waits = self.recommend()

        self.assertIn("Husarz recommends installing these optional add-ons.", output)
        self.assertIn("https://github.com/JuliusBrussee/caveman", output)
        self.assertEqual(output.count("https://"), 1)
        self.assertEqual(waits, 1)

        self.write(self.installation.codex / "skills/caveman/SKILL.md")
        self.assertEqual(self.recommend(), ("", 0))

    def test_recommendations_do_not_wait_if_either_stream_is_redirected(self):
        output, waits = self.recommend()
        self.assertEqual(waits, 1)
        self.assertIn("https://github.com/rtk-ai/rtk", output)
        self.assertEqual(output.count("https://"), 2)
        self.assertIn("https://github.com/JuliusBrussee/caveman", output)
        for stdin_tty, stdout_tty in ((False, True), (True, False), (False, False)):
            with self.subTest(stdin_tty=stdin_tty, stdout_tty=stdout_tty):
                self.assertEqual(self.recommend(stdin_tty=stdin_tty, stdout_tty=stdout_tty), (output, 0))

    def test_matches_caveman_plugin_but_rejects_directory_manifest(self):
        cache = self.installation.codex / "plugins" / "cache"
        (cache / "custom-marketplace/caveman/1/.codex-plugin/plugin.json").mkdir(parents=True)

        output, _ = self.recommend(program="rtk")

        self.assertIn("https://github.com/JuliusBrussee/caveman", output)
        self.assertEqual(output.count("https://"), 1)
        self.write(cache / "custom-marketplace/caveman/2/.codex-plugin/plugin.json")
        self.assertEqual(self.recommend(program="rtk"), ("", 0))

    @unittest.skipUnless(os.name == "nt", "Windows console input")
    def test_windows_nul_device_is_not_a_console(self):
        with open(os.devnull, "r") as stdin, open(os.devnull, "w") as stdout:
            self.assertFalse(husarz_addons.is_terminal(stdin))
            self.assertFalse(husarz_addons.is_terminal(stdout))

    @unittest.skipUnless(os.name == "nt", "Windows console input")
    def test_windows_wait_reads_one_key_after_prompt(self):
        out = io.StringIO()

        def read_key():
            self.assertEqual(out.getvalue(), "Press any key to continue...\n")
            return "x"

        with contextlib.redirect_stdout(out), patch("msvcrt.getwch", side_effect=read_key) as getwch:
            husarz_addons.wait_for_key()
        getwch.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
