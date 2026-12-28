import argparse
from contextlib import contextmanager
import errno
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile

if os.name == "nt":
    import msvcrt
else:
    import fcntl


SKILLS = (
    "husarz-development",
    "husarz-fix",
    "husarz-review-with-fixes",
    "husarz-review-without-fixes",
    "husarz-clean-code",
    "clean-code-separations",
    "simple-documentation",
    "test-case-designer",
    "verify-simplify-unit-tests",
)
PROFILES = ("kubica", "kopernik", "malysz", "pudzian")
INSTALLER = "husarz_installer.py"
LAUNCHER = "husarz.cmd" if os.name == "nt" else "husarz"


class InstallerError(RuntimeError):
    pass


class Installation:
    def __init__(self, codex_home=None):
        self.home = Path.home()
        self.codex = Path(codex_home or os.environ.get("CODEX_HOME") or self.home / ".codex").resolve()
        self.skills = self.home / ".agents" / "skills"
        self.bin = self.home / ".local" / "bin"
        self.state = self.home / ".local" / "state" / "husarz" / "install.json"

    @contextmanager
    def lock(self):
        self.state.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.state.with_name("lock")
        with lock_path.open("a+b") as lock:
            try:
                lock.seek(0)
                if os.name == "nt":
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise InstallerError(f"Another Husarz operation holds the lock at {lock_path}") from error
            yield

    def read_state(self):
        try:
            data = json.loads(self.state.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {"repo": "", "files": {}, "pending": {}}
        if (
            not isinstance(data, dict)
            or not isinstance(data.get("repo"), str)
            or any(not isinstance(data.get(key), dict) for key in ("files", "pending"))
        ):
            raise InstallerError(f"Invalid installation state at {self.state}")
        # Copies installed by earlier releases now belong to the user.
        for name in ("dotnet-implementation", "unit-test-writer"):
            standalone = str(self.skills.resolve() / name)
            data["files"].pop(standalone, None)
            data["pending"].pop(standalone, None)
        return data

    def save_state(self, data):
        with tempfile.TemporaryDirectory(dir=self.state.parent) as temp:
            entry = Path(temp) / self.state.name
            entry.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            entry.replace(self.state)

    def core(self, repo, *, restore_skills=False):
        data = self.read_state()
        self.clear_uninstall_stage(data)
        if restore_skills:
            data.pop("skills_uninstalled", None)
        skills = () if data.get("skills_uninstalled") else SKILLS
        files = {}
        for skill in skills:
            source = repo / "skills" / skill
            if not (source / "SKILL.md").is_file():
                raise InstallerError(f"Missing skill file at {source / 'SKILL.md'}")
            target = self.skills / skill
            alternate = self.codex / "skills" / skill
            if alternate != target and path_stat(alternate) and alternate.resolve() != target.resolve():
                raise InstallerError(f"Conflict with existing skill at {alternate}")
            files[target] = source

        for profile in PROFILES:
            name = f"husarz_{profile}.toml"
            files[self.codex / "agents" / name] = repo / "agents" / name

        files[self.bin / LAUNCHER] = repo / LAUNCHER
        files[self.bin / INSTALLER] = repo / INSTALLER

        changes = []
        desired = {}
        for target, source in files.items():
            target = target.parent.resolve() / target.name
            legacy = old_link(target, source, repo, data["repo"])
            before = fingerprint(target) if not legacy else legacy
            after = fingerprint(source)
            key = str(target)
            if after is None:
                raise InstallerError(f"Missing installation file at {source}")
            if before is not None and not legacy and before not in (
                data["files"].get(key),
                data["pending"].get(key),
            ):
                raise InstallerError(f"Conflict with existing or modified file at {target}")
            if before is not None and not legacy:
                data["files"][key] = before
            desired[key] = after
            if before != after:
                changes.append((target, source, before, after))

        # A retry recognizes both versions if an interruption follows a file replacement.
        data["pending"].update(desired)
        self.save_state(data)
        for target, source, before, after in changes:
            replace_payload(target, source, before, after)

        if os.name != "nt":
            launcher = self.bin / LAUNCHER
            mode = launcher.stat().st_mode
            if not mode & stat.S_IXUSR:
                launcher.chmod(mode | stat.S_IXUSR)

        data["repo"] = str(repo)
        data["codex_home"] = str(self.codex)
        data["files"].update(desired)
        data["pending"].clear()
        self.save_state(data)

    def clear_uninstall_stage(self, data):
        stage_path = data.pop("uninstall_stage", None)
        if stage_path is None:
            return
        if not isinstance(stage_path, str):
            raise InstallerError(f"Invalid uninstall directory in {self.state}")
        stage = Path(stage_path)
        if stage.parent != self.skills.resolve() or not stage.name.startswith(".husarz-uninstall-"):
            raise InstallerError(f"Invalid uninstall directory in {self.state}")
        if path_stat(stage):
            shutil.rmtree(stage)

    def uninstall(self, repo):
        data = self.read_state()
        self.clear_uninstall_stage(data)
        recorded_repo = Path(data["repo"]) if data["repo"] else None
        repo = repo or recorded_repo
        checkouts = {root for root in (repo, recorded_repo) if root}
        skills = self.skills.resolve()
        targets = []
        for skill in SKILLS:
            target = skills / skill
            key = str(target)
            legacy = repo and old_link(target, repo / "skills" / skill, repo, data["repo"])
            if not legacy and key not in data["files"] and key not in data["pending"]:
                continue
            if any(target.is_relative_to(root) or root.is_relative_to(target) for root in checkouts):
                raise InstallerError(f"Skill path overlaps the Husarz checkout at {target}")
            before = legacy or fingerprint(target)
            if before is None:
                continue
            if not legacy and before not in (data["files"].get(key), data["pending"].get(key)):
                raise InstallerError(f"Modified skill at {target}. Move it aside and retry uninstall.")
            targets.append((target, before))

        stage = None
        for target, before in targets:
            if before.startswith("link:"):
                if not target.is_symlink() or f"link:{os.readlink(target)}" != before:
                    raise InstallerError(f"Skill changed during uninstall at {target}")
                target.unlink()
            else:
                if stage is None:
                    # Record the directory first so an interrupted recursive delete can resume.
                    stage = Path(tempfile.mkdtemp(prefix=".husarz-uninstall-", dir=skills))
                    data["uninstall_stage"] = str(stage)
                    self.save_state(data)
                if fingerprint(target) != before:
                    raise InstallerError(f"Skill changed during uninstall at {target}")
                target.rename(stage / target.name)

        self.clear_uninstall_stage(data)
        if self.state.exists():
            for skill in SKILLS:
                key = str(skills / skill)
                data["files"].pop(key, None)
                data["pending"].pop(key, None)
            data["skills_uninstalled"] = True
            self.save_state(data)
        print(f"Removed {len(targets)} of {len(SKILLS)} bundled skills from the user installation.")


def path_stat(path):
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def fingerprint(path):
    info = path_stat(path)
    if info is None:
        return None
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise InstallerError(f"Unsupported link at {path}")
    if stat.S_ISREG(info.st_mode):
        return "file:" + hashlib.sha256(path.read_bytes()).hexdigest()
    if stat.S_ISDIR(info.st_mode):
        entries = [
            (child.name, fingerprint(child))
            for child in sorted(path.iterdir())
            if not generated_file(child)
        ]
        return "dir:" + hashlib.sha256(json.dumps(entries).encode()).hexdigest()
    raise InstallerError(f"Unsupported file type at {path}")


def generated_file(path):
    info = path_stat(path)
    if path.name == ".DS_Store" and info and stat.S_ISREG(info.st_mode):
        return True
    if path.name != "__pycache__" or not info or not stat.S_ISDIR(info.st_mode):
        return False
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return False
    return all(child.suffix == ".pyc" and stat.S_ISREG(child.lstat().st_mode) for child in path.iterdir())


def old_link(target, source, repo, previous_repo):
    if target.is_symlink() and source.parent.name in ("skills", "agents"):
        expected = [source.resolve()]
        if previous_repo:
            expected.append((Path(previous_repo) / source.relative_to(repo)).resolve())
        if target.resolve() in expected:
            return f"link:{os.readlink(target)}"
    return None


def replace_payload(target, source, before, after):
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".husarz-", dir=target.parent))
    payload = stage / "new"
    backup = stage / "previous"
    installed = False
    try:
        if source.is_dir():
            shutil.copytree(
                source,
                payload,
                symlinks=True,
                ignore=lambda directory, names: [
                    name for name in names if generated_file(Path(directory) / name)
                ],
            )
        else:
            shutil.copy2(source, payload, follow_symlinks=False)

        if target.is_symlink() and before and before.startswith("link:"):
            current = f"link:{os.readlink(target)}"
        else:
            current = fingerprint(target)
        if current != before or fingerprint(payload) != after:
            raise InstallerError(f"Installation files changed while copying {target}")

        if current is not None and (payload.is_dir() or target.is_dir()):
            target.rename(backup)
        try:
            payload.replace(target)
            installed = True
        except OSError:
            if path_stat(backup) and not path_stat(target):
                backup.rename(target)
            raise
    finally:
        if path_stat(backup) and not installed:
            print(f"The previous version is backed up at {backup}", file=sys.stderr)
        else:
            shutil.rmtree(stage)


def absolute_search_path():
    entries = (entry.strip('"') for entry in os.get_exec_path())
    return os.pathsep.join(entry for entry in entries if Path(entry).is_absolute())


def find_tool(name):
    if os.name != "nt":
        return shutil.which(name)
    suffixes = ("",) if Path(name).suffix else (".exe", ".cmd", ".bat")
    for directory in absolute_search_path().split(os.pathsep):
        if directory:
            for suffix in suffixes:
                path = Path(directory) / (name + suffix)
                if os.path.isfile(path):
                    return str(path)
    return None


def git(repo, *args, capture=True, check=True):
    env = dict(os.environ, LC_ALL="C", LANGUAGE="C")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_PREFIX"):
        env.pop(key, None)
    command = find_tool("git.exe" if os.name == "nt" else "git")
    if not command:
        raise InstallerError("Git was not found on PATH.")
    if os.name == "nt":
        env["PATH"] = absolute_search_path()
    return subprocess.run(
        [os.path.abspath(command), "-C", str(repo), *args],
        cwd=repo,
        capture_output=capture,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
        env=env,
    )


def require_checkout(repo):
    if not repo.is_dir() or not (repo / ".git").exists():
        raise InstallerError("Husarz checkout not found. Run install from the root of the clone.")
    root = Path(git(repo, "rev-parse", "--show-toplevel").stdout.removesuffix("\n"))
    if root.resolve() != repo.resolve():
        raise InstallerError(f"Invalid checkout directory at {repo}")


def update(installation):
    state = installation.read_state()
    if not state["repo"]:
        raise InstallerError("Run install from the root of the Husarz clone.")
    codex_home = state.get("codex_home")
    if not isinstance(codex_home, str) or not Path(codex_home).is_absolute():
        raise InstallerError("Codex directory was not recorded. Run install from the root of the Husarz clone.")
    repo = Path(state["repo"])
    require_checkout(repo)
    if git(repo, "status", "--porcelain", "--untracked-files=normal").stdout:
        raise InstallerError(f"The Husarz checkout has local changes at {repo}")

    branch = git(repo, "symbolic-ref", "--short", "HEAD").stdout.strip()
    remote = git(repo, "config", "--get", f"branch.{branch}.remote").stdout.strip()
    upstream = git(repo, "rev-parse", "--symbolic-full-name", "@{upstream}").stdout.strip()
    git(repo, "fetch", "--prune", "--", remote, capture=False)
    revision = git(repo, "rev-parse", "--verify", upstream).stdout.strip()
    if git(repo, "merge-base", "--is-ancestor", "HEAD", revision, check=False).returncode:
        raise InstallerError("The Husarz branch cannot be updated with a fast-forward merge.")

    git(repo, "merge", "--ff-only", "--no-overwrite-ignore", revision, capture=False)
    git(repo, "ls-files", "--error-unmatch", INSTALLER)
    if not (fingerprint(repo / INSTALLER) or "").startswith("file:"):
        raise InstallerError(f"Invalid installer file at {repo / INSTALLER}")
    refreshed = runpy.run_path(str(repo / INSTALLER))
    refreshed["Installation"](codex_home=codex_home).core(repo)
    print("Husarz updated.")


def main(argv=None):
    if sys.version_info < (3, 9):
        raise InstallerError("Husarz requires Python 3.9 or newer.")

    installation = Installation()
    repo = Path(__file__).resolve().parent
    installed = repo == installation.bin.resolve()
    parser = argparse.ArgumentParser(prog="husarz")
    parser.add_argument("command", choices=["update" if installed else "install", "uninstall"])
    args = parser.parse_args(argv)
    with installation.lock():
        if args.command == "uninstall":
            installation.uninstall(None if installed else repo)
            return
        if args.command == "update":
            update(installation)
            return
        require_checkout(repo)
        installation.core(repo, restore_skills=True)

    print("Husarz skills and profiles installed.")
    found = find_tool("husarz")
    if not found or Path(found).resolve() != (installation.bin / LAUNCHER).resolve():
        print(f'Add "{installation.bin}" to PATH to run husarz from anywhere.')
    from husarz_addons import recommend

    recommend(installation, find_tool)


def windows_error(error):
    messages = {
        errno.EACCES: "Permission denied",
        errno.EBUSY: "File or directory is in use",
        errno.EEXIST: "File or directory already exists",
        errno.EINVAL: "Invalid argument",
        errno.ENOENT: "File or directory not found",
        errno.ENOSPC: "No space left on the device",
        errno.ENOTDIR: "Expected a directory",
        errno.ENOTEMPTY: "Directory is not empty",
    }
    message = messages.get(error.errno, "System operation failed")
    winerror = getattr(error, "winerror", None)
    if winerror is not None:
        message += f" (Windows error {winerror})"
    elif error.errno is not None:
        message += f" (errno {error.errno})"

    paths = " to ".join(f'"{path}"' for path in (error.filename, error.filename2) if path is not None)
    return f"{message} for {paths}" if paths else message


if __name__ == "__main__":
    os.environ["LANGUAGE"] = "C"
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            encoding = "utf-8" if os.name == "nt" and not stream.isatty() else None
            stream.reconfigure(encoding=encoding, errors="backslashreplace")
    try:
        main()
    except (RuntimeError, OSError, ValueError, subprocess.CalledProcessError) as error:
        if os.name == "nt" and isinstance(error, OSError):
            message = windows_error(error)
        else:
            message = getattr(error, "stderr", None) or error
        print(f"Husarz: {message}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
