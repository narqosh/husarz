import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = (Path(__file__).resolve().parents[1] / "skills" / "husarz-development"
          / "scripts" / "context_usage.py")
spec = importlib.util.spec_from_file_location("context_usage", SCRIPT)
context_usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(context_usage)

LEAD = "01a22d0f-eec4-7573-9dbe-7e513bff4072"
OTHER = "ad04dc8f-7afc-4b6a-9757-1f5598376c50"


def sample(used, window=475000):
    return {
        "type": "event_msg",
        "payload": {
            "type": "token_count",
            "info": {
                "last_token_usage": {
                    "input_tokens": used - 300,
                    "cached_input_tokens": used - 407,
                    "output_tokens": 300,
                    "reasoning_output_tokens": 200,
                    "total_tokens": used,
                },
                "last_usage_includes_reasoning": True,
                "model_context_window": window,
                "total_token_usage": {"total_tokens": 9000000},
            },
            "rate_limits": {"primary": {"used_percent": 99}},
        },
    }


class ContextUsageTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name) / "codex-home"
        self.task = Path(temporary.name) / "task"
        self.task.mkdir()
        self.rollout = self.create_rollout(LEAD)
        environment = patch.dict(os.environ, CODEX_HOME=str(self.home), CODEX_THREAD_ID=LEAD)
        environment.start()
        self.addCleanup(environment.stop)

    def create_rollout(self, thread):
        path = (self.home / "sessions" / "2026" / "11" / "30"
                / f"rollout-2026-11-30T16-25-48-{thread}.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        self.append({"type": "session_meta", "payload": {"id": thread}}, path)
        return path

    def append(self, event, path=None):
        with (path or self.rollout).open("ab") as target:
            target.write(json.dumps(event).encode() + b"\n")

    def check(self):
        return context_usage.check(self.task)

    def test_equality_uses_the_last_response_total_and_includes_cache_and_fixed_tokens(self):
        self.append(sample(285000))
        self.assertEqual(self.check(), {
            "status": "continue", "used_tokens": 285000, "context_window": 475000,
        })
        self.append(sample(285001))
        self.assertEqual(self.check()["status"], "handoff")

    def test_first_check_uses_latest_sample_for_exact_thread(self):
        self.append(sample(400000))
        self.append(sample(100000))
        other = self.create_rollout(OTHER)
        self.append(sample(400000), other)
        self.assertEqual(self.check()["used_tokens"], 100000)
        self.assertEqual(self.check()["status"], "continue")

    def test_crossing_during_operation_survives_compaction_and_is_thread_specific(self):
        self.append(sample(100000))
        self.assertEqual(self.check()["status"], "continue")
        self.append(sample(400000))
        self.append({"type": "compacted", "payload": {"message": "summary"}})
        self.append(sample(100000))
        self.assertEqual(self.check()["used_tokens"], 400000)
        self.rollout.unlink()
        self.assertEqual(self.check()["status"], "handoff")
        other = self.create_rollout(OTHER)
        self.append(sample(100000), other)
        with patch.dict(os.environ, CODEX_THREAD_ID=OTHER):
            self.assertEqual(self.check()["status"], "continue")

    def test_compaction_invalidates_the_current_sample_until_another_arrives(self):
        self.append(sample(400000))
        self.append({"type": "compacted", "payload": {"message": "summary"}})
        self.assertEqual(self.check()["status"], "unavailable")
        self.append(sample(100000))
        self.assertEqual(self.check()["status"], "continue")
        self.append({"type": "event_msg", "payload": {"type": "context_compacted"}})
        self.assertEqual(self.check()["status"], "unavailable")

    def test_partial_and_invalid_rows_leave_latest_completed_sample_in_force(self):
        self.append(sample(100000))
        self.append(sample(100000, window=None))
        self.append({"type": "event_msg", "payload": {"type": "token_count", "info": None}})
        self.append({"type": "token_usage_record", "payload": {"thread_token_usage": 9999999}})
        event = json.dumps(sample(400000)).encode()
        with self.rollout.open("ab") as target:
            target.write(b"broken JSON\n" + event[:20])
        self.assertEqual(self.check()["used_tokens"], 100000)
        with self.rollout.open("ab") as target:
            target.write(event[20:] + b"\n")
        self.assertEqual(self.check()["status"], "handoff")

    def test_large_rollout_record_does_not_hide_an_operation_crossing(self):
        self.append(sample(100000))
        self.assertEqual(self.check()["status"], "continue")
        self.append(sample(400000))
        self.append({"type": "response_item", "payload": {"output": "test output" * 30000}})
        self.append(sample(100000))
        self.assertEqual(self.check()["status"], "handoff")

    def test_unavailable_for_missing_thread_or_mismatched_session_metadata(self):
        self.rollout.write_text(json.dumps({"type": "session_meta", "payload": {"id": OTHER}}) + "\n")
        self.append(sample(400000))
        self.assertEqual(self.check()["status"], "unavailable")
        with patch.dict(os.environ, CODEX_THREAD_ID=""):
            self.assertEqual(self.check()["status"], "unavailable")
        with patch.dict(os.environ, CODEX_THREAD_ID=OTHER):
            self.assertEqual(self.check()["status"], "unavailable")

    def test_unreadable_rollout_returns_unavailable(self):
        with patch.object(context_usage, "matching_rollout", side_effect=PermissionError):
            self.assertEqual(self.check()["status"], "unavailable")

    def test_cli_prints_the_same_status_as_check(self):
        self.append(sample(100000))
        completed = subprocess.run([sys.executable, SCRIPT, self.task], check=True,
                                   capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), self.check())

    def test_one_shot_report_checks_context_after_the_operation(self):
        progress = (SCRIPT.parents[1] / "assets/progress.md").read_text()
        for key in ("Title", "Current", "Next"):
            progress = progress.replace(f"| {key} | |", f"| {key} | Test operation |")
        (self.task / "progress.md").write_text(progress)
        report = [sys.executable, "-B", SCRIPT.with_name("report.py"), self.task]
        self.append(sample(285000))
        first = subprocess.check_output(report, text=True).splitlines()
        self.assertTrue(Path(first[0]).is_file())
        self.assertEqual(json.loads(first[1])["status"], "continue")

        self.append(sample(285001))
        self.append(sample(100000))
        second = subprocess.check_output(report, text=True).splitlines()
        self.assertEqual(json.loads(second[1])["status"], "handoff")


if __name__ == "__main__":
    unittest.main()
