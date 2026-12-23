"""python3 -m unittest discover -s scripts"""
import base64
import unittest
from datetime import datetime, timezone

import codeql_guard as g

NOW = datetime(2026, 1, 20, tzinfo=timezone.utc)
R = f"repos/{g.ORG}/x"


def job(lang, conclusion="success", step="Run github/codeql-action/analyze@abc", prefix=""):
    return {"name": f"{prefix}analyze ({lang})", "completed_at": "2026-01-19T00:00:00Z",
            "steps": [{"name": step, "conclusion": conclusion}]}


def file(text):
    return {"content": base64.b64encode(text.encode()).decode()}


def runs(day, event="push", status="completed"):
    return {"workflow_runs": [{"id": 7, "event": event, "status": status,
                               "created_at": f"2026-01-{day}T00:00:00Z"}]}


def api(**change):
    """A healthy repository with Rust code; `change` replaces answers (a number is an HTTP error)."""
    answers = {
        "state": {"state": "active"},
        "file": file("upload: always"),
        "setup": {"state": "not-configured"},
        "languages": {"Rust": 10, "Shell": 5},
        "runs": runs(19),
        "jobs": {"jobs": [job("rust", prefix="codeql / "), job("actions")]},
        "flows": {"workflows": [{"id": 1, "path": g.WORKFLOW},
                                {"id": 2, "path": "dynamic/github-code-scanning/codeql"}]},
        "own_runs": runs(19),
        "default_runs": runs(10),
    } | change

    def get(path):
        for part, name in (("actions/workflows/codeql.yml/runs", "runs"),
                           ("actions/workflows/codeql.yml", "state"), ("contents/", "file"),
                           ("code-scanning/default-setup", "setup"), ("languages", "languages"),
                           ("actions/runs/7/jobs", "jobs"), ("actions/workflows?", "flows"),
                           ("actions/workflows/1/", "own_runs"), ("actions/workflows/2/", "default_runs")):
            if path.startswith(f"{R}/{part}"):
                if isinstance(answers[name], int):
                    raise g.ApiError(answers[name], f"HTTP {answers[name]}")
                return answers[name]
        raise AssertionError(path)
    return get


class Guard(unittest.TestCase):
    def problems(self, **change):
        return g.check(api(**change), "x", "main", NOW)

    def test_healthy(self):
        self.assertEqual(self.problems(), [])

    def test_workflow_missing_or_switched_off(self):
        self.assertEqual(self.problems(state=404, file=404, runs=404), ["no codeql.yml"])
        self.assertEqual(self.problems(state={"state": "disabled_manually"}),
                         ["codeql.yml is not active (disabled_manually)"])

    def test_default_setup_on(self):
        self.assertEqual(self.problems(setup={"state": "configured"}), ["default setup is on"])

    def test_default_setup_unreadable_uses_the_runs(self):
        self.assertEqual(self.problems(setup=403), [])
        self.assertEqual(len(self.problems(setup=403, default_runs=runs(20))), 1)

    def test_analysis_missing_failed_or_skipped(self):
        for bad in ([], [job("rust", "failure")], [job("rust", "skipped")],
                    [job("rust", step="Post Run github/codeql-action/analyze@abc")]):
            self.assertEqual(self.problems(jobs={"jobs": [job("actions"), *bad]}),
                             ["rust: no analysis in the last 8 days"])

    def test_runs_that_do_not_count(self):
        for r in ({"workflow_runs": []}, runs(19, event="pull_request"), runs(19, status="queued")):
            self.assertEqual(len(self.problems(runs=r)), 2)  # both languages

    def test_results_not_uploaded(self):
        self.assertEqual(len(self.problems(file=file("  with:\n    upload: never\n"))), 1)

    def test_unreadable_is_a_problem(self):
        for status in (403, 404):
            self.assertEqual(self.problems(runs=status), [f"analyses: could not be read (HTTP {status})"])

    def test_report(self):
        self.assertIn("in order in all 1", g.report({"x": []}))
        self.assertIn("| x | a; b |", g.report({"x": ["a", "b"], "y": []}))


if __name__ == "__main__":
    unittest.main()
