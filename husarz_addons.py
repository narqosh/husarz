import os
import sys


ADDONS = (
    ("RTK", "https://github.com/rtk-ai/rtk"),
    ("Ponytail", "https://github.com/DietrichGebert/ponytail"),
    ("Caveman", "https://github.com/JuliusBrussee/caveman"),
)


def is_file(path):
    try:
        return path.is_file()
    except OSError:
        return False


def skill_present(installation, name):
    roots = (installation.skills, installation.codex / "skills")
    if any(is_file(root / name / "SKILL.md") for root in roots):
        return True

    cache = installation.codex / "plugins" / "cache"
    manifests = ("plugin.json", ".codex-plugin/plugin.json")
    try:
        return any(
            is_file(version / manifest)
            for version in cache.glob(f"*/{name}/*")
            for manifest in manifests
        )
    except OSError:
        return False


def rtk_present(installation, find_tool):
    if find_tool("rtk"):
        return True
    local = installation.bin / ("rtk.exe" if os.name == "nt" else "rtk")
    return is_file(local) and os.access(local, os.X_OK)


def is_terminal(stream):
    if not stream.isatty():
        return False
    if os.name != "nt":
        return True

    from ctypes import byref, windll
    from ctypes.wintypes import DWORD, HANDLE
    from msvcrt import get_osfhandle

    try:
        handle = HANDLE(get_osfhandle(stream.fileno()))
    except (OSError, ValueError):
        return False
    mode = DWORD()
    return bool(windll.kernel32.GetConsoleMode(handle, byref(mode)))


def wait_for_key():
    prompt = "Press any key to continue..."
    if os.name == "nt":
        import msvcrt

        print(prompt, flush=True)
        msvcrt.getwch()
        return

    import termios
    import tty

    fd = sys.stdin.fileno()
    settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd, termios.TCSANOW)
        print(prompt, flush=True)
        os.read(fd, 1)
    finally:
        termios.tcsetattr(fd, termios.TCSAFLUSH, settings)


def recommend(installation, find_tool):
    missing = []
    for name, url in ADDONS:
        present = rtk_present(installation, find_tool) if name == "RTK" else skill_present(installation, name.lower())
        if not present:
            missing.append(f"  {name}  {url}")
    if not missing:
        return

    print("Husarz recommends installing these optional add-ons.")
    print("\n".join(missing))
    if is_terminal(sys.stdin) and is_terminal(sys.stdout):
        wait_for_key()
