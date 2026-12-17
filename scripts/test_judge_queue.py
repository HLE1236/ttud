"""Run with python -m unittest scripts.test_judge_queue from the project root."""
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import server


class JudgeQueueTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for target, key, value in [
            (server, "DB_PATH", str(Path(tmp.name) / "test.db")),
            (server.judge_workers, "submit", lambda *args: None),
        ]:
            change = patch.object(target, key, value)
            change.start()
            self.addCleanup(change.stop)
        server.init_db()
        with closing(server.get_db()) as conn, conn:
            conn.executemany("INSERT OR REPLACE INTO settings VALUES (?, ?)",
                             [("practice_delay_sec", "30"), ("exam_delay_sec", "5")])
        self.body = dict(problem_id="hs-add-two-integers", code="int main(){}")

    def test_restart_before_release(self):
        pid = self.body["problem_id"]
        result = dict(problem_id=pid, verdict="AC", passed=1, total=1,
                      max_time_ms=1, compile_error="", details=[])
        with patch.object(server.time, "time", return_value=100):
            job, status = server.enqueue_submission(self.body)
            self.assertEqual(status, 202)
            self.assertEqual(server.enqueue_submission(self.body)[1], 409)
            with patch.object(server, "evaluate_submission", return_value=(result, 200)):
                server.run_job(job["id"], pid, self.body["code"])
        with patch.object(server.time, "time", return_value=129.99):
            server.init_db()
            self.assertNotIn("result", server.job_updates()[0])
            with closing(server.get_db()) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0], 0)
        with patch.object(server.time, "time", return_value=130):
            server.init_db()
            for _ in range(2):
                published = server.job_updates()[0]["result"]
                self.assertEqual(published["verdict"], "AC")
                self.assertEqual(published["problem_status"]["attempts"], 1)

    def test_deadline_and_interrupted_job(self):
        with patch.object(server.time, "time", return_value=100):
            exam = dict(self.body, session="test", deadline=100000)
            self.assertEqual(server.enqueue_submission(exam)[1], 400)
            exam["deadline"] += 1
            self.assertEqual(server.enqueue_submission(exam)[1], 202)
            with closing(server.get_db()) as conn:
                self.assertEqual(conn.execute("SELECT release_at FROM judge_jobs").fetchone()[0], 105)
            server.init_db()
            self.assertTrue(server.job_updates()[0]["error"])
            self.assertEqual(server.enqueue_submission(self.body)[1], 202)
