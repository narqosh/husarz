from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4


SCRIPT = Path(__file__).resolve().parents[1] / "skills/husarz-development/scripts/context_handoff.py"


class HandoffTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.task = Path(tmp.name)
        self.source = str(uuid4())
        self.destination = str(uuid4())
        self.journal = self.task / "progress.md"
        self.journal.write_text(f"## Context checkpoint {self.source}\nNext: review.\n")

    def invoke(self, action, current, *args, success=True):
        result = subprocess.run(
            [sys.executable, SCRIPT, action, self.task, *args],
            env={**os.environ, "CODEX_THREAD_ID": current},
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr or result.stdout)
        return result.stdout.strip()

    def test_concurrent_dispatch_and_destination_start_before_receipt(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(lambda _: self.invoke("prepare", self.source), range(2)))
        self.assertCountEqual(outcomes, [f"CREATE {self.source}", f"PENDING {self.source}"])
        self.assertEqual(self.invoke("resume", self.destination, self.source), f"RESUME {self.destination}")
        self.invoke("sent", self.source, self.destination)
        self.assertEqual(self.invoke("prepare", self.source), f"SENT {self.destination}")
        self.invoke("resume", str(uuid4()), self.source, success=False)
        self.invoke("release", self.source, success=False)

    def test_definite_failure_can_retry_after_saved_checkpoint(self):
        self.journal.write_text("## Task in progress\n")
        self.invoke("prepare", self.source, success=False)
        self.journal.write_text(f"## Context checkpoint {self.source}\nNext: run tests.\n")
        self.invoke("prepare", self.source)
        self.invoke("release", self.source)
        self.assertEqual(self.invoke("prepare", self.source), f"CREATE {self.source}")
        self.invoke("sent", self.source, self.destination)
        self.invoke("resume", self.destination, self.source)

    def test_only_last_destination_can_continue_a_chain(self):
        self.invoke("prepare", self.source)
        self.invoke("resume", self.destination, self.source)
        visitor = str(uuid4())
        self.assertEqual(self.invoke("status", visitor), f"SENT {self.destination}")
        self.assertEqual(self.invoke("prepare", visitor), f"SENT {self.destination}")
        with self.journal.open("a") as stream:
            stream.write(f"\n## Context checkpoint {self.destination}\nNext: review.\n")
        self.invoke("prepare", self.destination)
        self.assertEqual(self.invoke("status", visitor), f"PENDING {self.destination}")
        self.invoke("resume", visitor, self.destination)
        self.assertEqual(self.invoke("status", visitor), "ACTIVE")
        self.assertEqual(self.invoke("status", self.source), f"SENT {visitor}")
        self.invoke("resume", self.destination, self.source, success=False)
        recovery = str(uuid4())
        self.invoke("takeover", self.source, visitor, success=False)
        self.invoke("takeover", recovery, self.destination, success=False)
        self.invoke("takeover", recovery, visitor)
        self.assertEqual(self.invoke("status", visitor), f"SENT {recovery}")


if __name__ == "__main__":
    unittest.main()
