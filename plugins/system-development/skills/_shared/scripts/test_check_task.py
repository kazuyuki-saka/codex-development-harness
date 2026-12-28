"""Exercise the task-checking CLI against a temporary Git worktree."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().with_name("check_task.py")
TEMPLATE = SCRIPT.parent.parent / "templates" / "impact.json"


class CheckTaskTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.task_path = self.root / ".agent-task.json"
        self.git("init", "--quiet")
        self.git("-c", "user.name=Task Test", "-c", "user.email=test@example.invalid",
                 "commit", "--allow-empty", "--no-gpg-sign", "--quiet", "-m", "Base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.record = json.loads(TEMPLATE.read_text(encoding="utf-8"))
        self.record["request_id"] = "current"
        self.record["tasks"] = [self.task("Current task", "current")]
        for area in self.record["areas"].values():
            area.update(decision="not_needed", reason="Outside this fixture")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              capture_output=True, text=True).stdout

    def task(self, title, request_id=None, status="done", **extra):
        task = dict(title=title, owner="担当者", status=status, acceptance="Acceptance", **extra)
        if request_id is not None:
            task["request_id"] = request_id
        return task

    def run_gate(self, command, error=None):
        self.task_path.write_text(json.dumps(self.record), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), command, "--task", self.task_path.name, "--base", self.base],
            cwd=self.root, capture_output=True, text=True, encoding="utf-8",
        )
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(error, result.stderr)
            self.assertEqual(result.stdout, "")
        return result.stdout

    def test_displays_all_current_tasks_and_only_current_tasks(self):
        self.record["tasks"] = [
            self.task("Legacy history"),
            self.task("Other history", "older"),
            *[self.task(f"Current {i}", "current", result=f"Result {i}") for i in range(5)],
            self.task("Current cancelled", "current", status="cancelled", reason="Replaced"),
        ]
        (self.root / "review.md").write_text("Reviewed", encoding="utf-8")
        self.record["areas"]["review"].update(decision="needed", reason="Review", evidence=["review.md"])
        plan = self.run_gate("plan")
        self.record["diff_sha256"] = self.run_gate("digest").strip()
        finish = self.run_gate("finish")
        for output in (plan, finish):
            for i in range(5):
                self.assertIn(f"Current {i}", output)
            self.assertIn("Current cancelled", output)
            self.assertIn("Replaced", output)
            for hidden in ("Legacy history", "Other history", "省略"):
                self.assertNotIn(hidden, output)
        for label in ("担当者", "Acceptance", "影響領域", "独立レビュー"):
            self.assertIn(label, plan)
            self.assertNotIn(label, finish)
        for i in range(5):
            self.assertIn(f"Result {i}", finish)

    def test_missing_or_blank_result_fails_finish_only_for_current_done(self):
        self.record["tasks"].append(self.task("Legacy history"))
        self.record["diff_sha256"] = self.run_gate("digest").strip()
        self.run_gate("plan")
        self.run_gate("finish", "task 1: result required")
        self.record["tasks"][0]["result"] = "  "
        self.run_gate("finish", "task 1: result required")
        self.record["tasks"][0]["result"] = "Done"
        self.run_gate("finish")

    def test_retained_tasks_are_still_validated(self):
        self.record["tasks"][0]["result"] = "Done"
        self.record["diff_sha256"] = self.run_gate("digest").strip()
        for request_id in (None, "older"):
            with self.subTest(request_id=request_id):
                history = self.task("Open history", request_id, status="blocked")
                self.record["tasks"][1:] = [history]
                self.assertNotIn("Open history", self.run_gate("plan"))
                self.run_gate("finish", "task 2: blocked remains open")
                history["owner"] = ""
                self.run_gate("plan", "task 2: missing owner")

    def test_request_id_validation(self):
        item = self.record["tasks"][0]
        for invalid in (None, " ", 123):
            with self.subTest(value=invalid):
                self.record["request_id"] = invalid
                self.run_gate("plan", "task record: request_id must be a nonempty string")
                self.record["request_id"] = "current"
                item["request_id"] = invalid
                self.run_gate("plan", "task 1: request_id must be a nonempty string")
        item["request_id"] = "older"
        self.run_gate("plan", "no tasks match")
        self.run_gate("finish", "no tasks match")
        del self.record["request_id"]
        self.run_gate("plan", "task 1: request_id requires a top-level request_id")

    def test_complete_legacy_record_retains_plan_and_finish_output(self):
        del self.record["request_id"]
        self.record["tasks"] = [self.task(f"Legacy {i}") for i in range(4)]
        self.record["diff_sha256"] = self.run_gate("digest").strip()
        plan = self.run_gate("plan")
        self.assertEqual(self.run_gate("finish"), plan)
        self.assertNotIn("Legacy 0", plan)
        self.assertIn("Legacy 1", plan)
        self.assertIn("完了 1 件を省略", plan)

    def test_finish_checks_evidence_db_and_stale_digest(self):
        self.record["tasks"][0]["result"] = "Done"
        schema = self.root / "schema.sql"
        schema.write_text("CREATE TABLE example (id INTEGER);", encoding="utf-8")
        self.record["diff_sha256"] = self.run_gate("digest").strip()
        self.run_gate("finish", "db must be needed for changed DB paths: schema.sql")
        db = self.record["areas"]["db"]
        db.update(decision="investigate", reason="Check schema")
        self.run_gate("finish", "db: investigate remains open")
        db.update(decision="needed", reason="Schema changed")
        self.run_gate("finish", "db: evidence required")
        db["evidence"] = ["schema.sql"]
        self.run_gate("finish")
        schema.write_text("CREATE TABLE example (id TEXT);", encoding="utf-8")
        self.run_gate("finish", "missing or stale diff_sha256")
        schema.unlink()
        self.run_gate("finish", "expected a regular repository file: 'schema.sql'")


if __name__ == "__main__":
    unittest.main()
