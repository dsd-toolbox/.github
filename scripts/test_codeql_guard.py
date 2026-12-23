"""python3 -m unittest discover -s scripts"""
import unittest
from datetime import datetime, timezone

import codeql_guard as g

NOW = datetime(2026, 1, 20, tzinfo=timezone.utc)
R = f"repos/{g.ORG}/x"


def analysis(lang, day, key=g.WORKFLOW + ":analyze", error=""):
    return {"category": f"/language:{lang}", "analysis_key": key, "error": error,
            "created_at": f"2026-01-{day:02}T00:00:00Z"}


def api(**change):
    """A healthy repository with Rust code; `change` replaces answers (a number is an HTTP error)."""
    answers = {
        "state": {"state": "active"},
        "file": {},
        "setup": {"state": "not-configured"},
        "languages": {"Rust": 10, "Shell": 5},
        "analyses": [analysis("rust", 19), analysis("actions", 19)],
        "flows": {"workflows": [{"id": 1, "path": g.WORKFLOW},
                                {"id": 2, "path": "dynamic/github-code-scanning/codeql"}]},
        "own_runs": {"workflow_runs": [{"created_at": "2026-01-19T00:00:00Z"}]},
        "default_runs": {"workflow_runs": [{"created_at": "2026-01-10T00:00:00Z"}]},
    } | change

    def get(path):
        for part, name in ((f"{R}/actions/workflows/codeql.yml", "state"), (f"{R}/contents/", "file"),
                           (f"{R}/code-scanning/default-setup", "setup"), (f"{R}/languages", "languages"),
                           (f"{R}/code-scanning/analyses", "analyses"),
                           (f"{R}/actions/workflows?", "flows"), (f"{R}/actions/workflows/1/", "own_runs"),
                           (f"{R}/actions/workflows/2/", "default_runs")):
            if path.startswith(part):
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
        self.assertEqual(self.problems(state=404, file=404), ["no codeql.yml"])
        self.assertEqual(self.problems(state={"state": "disabled_manually"}),
                         ["codeql.yml is not active (disabled_manually)"])

    def test_default_setup_on(self):
        self.assertEqual(self.problems(setup={"state": "configured"}), ["default setup is on"])

    def test_default_setup_unreadable_uses_the_runs(self):
        self.assertEqual(self.problems(setup=403), [])
        later = {"workflow_runs": [{"created_at": "2026-01-20T00:00:00Z"}]}
        self.assertEqual(len(self.problems(setup=403, default_runs=later)), 1)

    def test_analysis_missing_stale_failed_or_from_the_default_setup(self):
        ok = analysis("actions", 19)
        for bad in ([], [analysis("rust", 12)], [analysis("rust", 19, error="x")],
                    [analysis("rust", 19, key="dynamic/github-code-scanning/codeql:analyze")]):
            p = self.problems(analyses=[ok, *bad])
            self.assertEqual(len(p), 1, bad)
            self.assertTrue(p[0].startswith("rust: "), p)

    def test_unreadable_is_a_problem(self):
        self.assertEqual(self.problems(analyses=403), ["analyses: could not be read (HTTP 403)"])
        self.assertEqual(len(self.problems(analyses=404)), 2)  # none found, for both languages

    def test_report(self):
        self.assertIn("in order in all 1", g.report({"x": []}))
        self.assertIn("| x | a; b |", g.report({"x": ["a", "b"], "y": []}))


if __name__ == "__main__":
    unittest.main()
