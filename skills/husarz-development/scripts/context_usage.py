#!/usr/bin/env python3
"""Measure the lead's Codex context window and retain a detected crossing."""

import argparse
import json
import os
from pathlib import Path
import tempfile
from uuid import UUID


def read_object(data):
    try:
        value = json.loads(data)
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def matching_rollout(thread):
    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    paths = (codex_home / "sessions").rglob(f"rollout-*-{thread}.jsonl")
    path = next(paths, None)
    return path if next(paths, None) is None else None


def reverse_lines(source, position, start):
    """Yield byte offsets and lines, starting with the unfinished tail."""
    fragments = []
    while position > start:
        size = min(position - start, 65536)
        position -= size
        source.seek(position)
        block = source.read(size)
        if len(block) != size:
            raise OSError("Rollout shrank while reading")
        lines = block.split(b"\n")
        if len(lines) == 1:
            fragments.append(block)
            continue
        fragments.append(lines.pop())
        offset = position + size - len(fragments[-1])
        yield offset, b"".join(reversed(fragments))
        for line in reversed(lines[1:]):
            offset -= len(line) + 1
            yield offset, line
        fragments = [lines[0]]
    yield start, b"".join(reversed(fragments))


def context_sample(payload):
    info = payload.get("info")
    if not isinstance(info, dict):
        return None
    last_usage = info.get("last_token_usage")
    if not isinstance(last_usage, dict):
        return None
    used = last_usage.get("total_tokens")
    window = info.get("model_context_window")
    if type(used) is not int or used < 0 or type(window) is not int or window <= 0:
        return None
    status = "handoff" if used * 5 > window * 3 else "continue"
    return {"status": status, "used_tokens": used, "context_window": window}


def inspect_rollout(source, previous, prior_result):
    end = source.seek(0, os.SEEK_END)
    if previous == end:
        return end, prior_result
    if previous is not None and previous > end:
        previous = None
    lines = reverse_lines(source, end, previous or 0)
    cursor, _ = next(lines)
    current = {"status": "unavailable"}
    current_resolved = False
    for _, line in lines:
        if current_resolved and previous is None:
            break
        if not any(marker in line for marker in (
            b'"token_count"', b'"compacted"', b'"context_compacted"', b'"thread_rolled_back"'
        )):
            continue
        event = read_object(line)
        event_type = event.get("type")
        payload = event.get("payload")
        if event_type == "compacted":
            current_resolved = True
        if event_type != "event_msg" or not isinstance(payload, dict):
            continue
        if payload.get("type") in ("context_compacted", "thread_rolled_back"):
            current_resolved = True
        if payload.get("type") != "token_count":
            continue
        sample = context_sample(payload)
        if sample is None:
            continue
        if sample["status"] == "handoff":
            return cursor, sample
        if not current_resolved:
            current = sample
            current_resolved = True
    if previous is not None and not current_resolved:
        current = prior_result
    return cursor, current


def load_state(path):
    try:
        return read_object(path.read_bytes())
    except FileNotFoundError:
        return {}


def save_state(path, value):
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as pending:
        temporary = Path(pending.name)
        try:
            json.dump(value, pending)
            pending.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def check(task):
    """Return continue, handoff, or unavailable for the current lead."""
    unavailable = {"status": "unavailable"}
    try:
        thread = str(UUID(os.environ.get("CODEX_THREAD_ID", "")))
    except ValueError:
        return unavailable
    private = task / ".context-usage"
    cursor_path = private / f"{thread}.json"
    handoff_path = private / f"{thread}.handoff.json"
    try:
        handoff = load_state(handoff_path)
        if handoff.get("status") == "handoff":
            return handoff
        path = matching_rollout(thread)
        if path is None:
            return unavailable
        with path.open("rb") as source:
            meta = read_object(source.readline())
            payload = meta.get("payload")
            if (meta.get("type") != "session_meta" or not isinstance(payload, dict)
                    or payload.get("id") != thread):
                return unavailable
            stat = os.fstat(source.fileno())
            identity = [stat.st_dev, stat.st_ino]
            state = load_state(cursor_path)
            previous = state.get("cursor")
            prior_result = state.get("result")
            if (state.get("file") != identity or type(previous) is not int or previous < 0
                    or not isinstance(prior_result, dict)
                    or prior_result.get("status") not in ("continue", "unavailable")):
                previous = None
            cursor, result = inspect_rollout(source, previous, prior_result)
    except OSError:
        return unavailable

    try:
        if result["status"] == "handoff":
            save_state(handoff_path, result)
            return result
        save_state(cursor_path, {"file": identity, "cursor": cursor, "result": result})
        # A concurrent lower reading must leave the crossing in force.
        handoff = load_state(handoff_path)
        return handoff if handoff.get("status") == "handoff" else result
    except OSError:
        if result["status"] == "handoff":
            return {**result, "persisted": False}
        return unavailable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.task_dir)))


if __name__ == "__main__":
    main()
