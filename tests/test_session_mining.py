import json
import tempfile
import unittest
from pathlib import Path

from session_mining.cli import features, read_session, run, text_of


class SessionMiningTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Path(__file__).parent / "fixtures" / "mechanism-session.jsonl"

    def test_extracts_roles_and_session_id(self):
        sid, user, assistant = read_session(self.fixture)
        self.assertEqual(sid, "fixture-context-001")
        self.assertIn("repository map", user)
        self.assertIn("test passed", assistant)

    def test_mechanism_features_are_explainable(self):
        score, detail, topics = features("request prompt before revise after verify", "failure test passed")
        self.assertGreater(score, 0)
        self.assertGreater(detail["evidence"], 0)
        self.assertGreater(detail["sequence"], 0)
        self.assertIn("prompt-engineering", topics)

    def test_run_writes_sqlite_and_report(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            count = run([self.fixture.parent], output)
            self.assertEqual(count, 1)
            self.assertTrue((output / "corpus.sqlite").exists())
            report = (output / "selection.md").read_text()
            self.assertIn("fixture-context-001", report)

    def test_nested_values_are_bounded(self):
        value = "safe"
        for _ in range(40):
            value = [value]
        self.assertEqual(text_of(value), "")


if __name__ == "__main__":
    unittest.main()
