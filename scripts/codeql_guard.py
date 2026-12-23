#!/usr/bin/env python3
"""Checks that no repository of the organisation silently loses its CodeQL scans.

For every public repository that is not archived:
  - .github/workflows/codeql.yml exists on the default branch and the workflow is active;
  - the default setup is off (it disables the repository's own workflow and refuses its uploads);
  - every language of the repository that CodeQL supports, and GitHub Actions, has an analysis on
    the default branch, uploaded without an error by the repository's own workflow, that is less
    than MAX_AGE_DAYS old.

Reads only, through `gh api`. Prints a Markdown report. Exit status: 0 all well, 1 something is
missing, 2 the check itself could not run. Anything that cannot be read counts as missing: a
check that sees nothing must not look healthy.
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone

ORG = "dsd-toolbox"
WORKFLOW = ".github/workflows/codeql.yml"
MAX_AGE_DAYS = 8  # a weekly schedule plus a day of slack
MAX_PAGES = 5
# GitHub's language names and CodeQL's.
CODEQL = {
    "C": "c-cpp", "C++": "c-cpp", "C#": "csharp", "Go": "go", "Java": "java-kotlin",
    "Kotlin": "java-kotlin", "JavaScript": "javascript-typescript",
    "TypeScript": "javascript-typescript", "Python": "python", "Ruby": "ruby", "Rust": "rust",
    "Swift": "swift",
}


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def gh(path: str):
    try:
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        raise ApiError(0, "no answer in time") from None
    if p.returncode == 0:
        return json.loads(p.stdout)
    try:
        body = json.loads(p.stdout)
        status = int(body.get("status", 0))
    except (ValueError, AttributeError):
        status = 0
    raise ApiError(status, f"HTTP {status}" if status else "no answer")


def age(stamp: str, now: datetime) -> timedelta:
    return now - datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def own_analyses(get, repo: str, branch: str, wanted: set[str]) -> dict[str, str]:
    """Newest good analysis per language from the repository's own workflow: {language: time}."""
    found: dict[str, str] = {}
    for page in range(1, MAX_PAGES + 1):
        batch = get(f"repos/{ORG}/{repo}/code-scanning/analyses?tool_name=CodeQL"
                    f"&ref=refs/heads/{branch}&per_page=100&page={page}")
        for a in batch:
            lang = a["category"].removeprefix("/language:")
            if a["analysis_key"].startswith(WORKFLOW + ":") and not a.get("error"):
                found[lang] = max(found.get(lang, ""), a["created_at"])
        if len(batch) < 100 or wanted <= found.keys():
            break
    return found


def default_setup_problem(get, repo: str, branch: str) -> str | None:
    """The setting itself needs an administration token; without one, look at who ran last."""
    try:
        state = get(f"repos/{ORG}/{repo}/code-scanning/default-setup")["state"]
        return None if state == "not-configured" else "default setup is on"
    except ApiError as e:
        if e.status not in (401, 403, 404):
            return f"default setup: could not be read ({e})"
    flows = get(f"repos/{ORG}/{repo}/actions/workflows?per_page=100")["workflows"]
    newest = {}
    for f in flows:
        kind = {"dynamic/github-code-scanning/codeql": "default", WORKFLOW: "own"}.get(f["path"])
        if kind:
            runs = get(f"repos/{ORG}/{repo}/actions/workflows/{f['id']}/runs"
                       f"?branch={branch}&per_page=1")["workflow_runs"]
            newest[kind] = runs[0]["created_at"] if runs else ""
    if newest.get("default", "") > newest.get("own", ""):
        return "default setup looks on (it ran after the last run of codeql.yml)"
    return None


def check(get, repo: str, branch: str, now: datetime) -> list[str]:
    problems = []
    try:
        state = get(f"repos/{ORG}/{repo}/actions/workflows/codeql.yml")["state"]
        if state != "active":
            problems.append(f"codeql.yml is not active ({state})")
    except ApiError as e:
        problems.append("no codeql.yml" if e.status == 404 else f"codeql.yml: could not be read ({e})")
    try:
        get(f"repos/{ORG}/{repo}/contents/{WORKFLOW}?ref={branch}")
    except ApiError as e:
        if "no codeql.yml" not in problems:
            problems.append(f"codeql.yml not on {branch} ({e})")
    try:
        problem = default_setup_problem(get, repo, branch)
        if problem:
            problems.append(problem)
    except ApiError as e:
        problems.append(f"default setup: could not be read ({e})")
    try:
        wanted = {CODEQL[n] for n in get(f"repos/{ORG}/{repo}/languages") if n in CODEQL} | {"actions"}
        try:
            found = own_analyses(get, repo, branch, wanted)
        except ApiError as e:
            if e.status != 404:  # 404: "no analysis found"
                raise
            found = {}
        for lang in sorted(wanted):
            if lang not in found:
                problems.append(f"{lang}: no analysis from codeql.yml")
            elif age(found[lang], now) >= timedelta(days=MAX_AGE_DAYS):
                problems.append(f"{lang}: last analysis {found[lang][:10]}")
    except ApiError as e:
        problems.append(f"analyses: could not be read ({e})")
    return problems


def repositories(get) -> list[tuple[str, str]]:
    out, page = [], 1
    while True:
        batch = get(f"orgs/{ORG}/repos?type=public&per_page=100&page={page}")
        out += [(r["name"], r["default_branch"]) for r in batch if not r["archived"]]
        if len(batch) < 100:
            return sorted(out, key=lambda r: r[0].lower())
        page += 1


def report(results: dict[str, list[str]]) -> str:
    bad = {r: p for r, p in results.items() if p}
    lines = [f"CodeQL is missing or stale in {len(bad)} of {len(results)} repositories." if bad
             else f"CodeQL is in order in all {len(results)} repositories.", ""]
    if bad:
        lines += ["| Repository | Missing |", "|---|---|"]
        lines += [f"| {r} | {'; '.join(p)} |" for r, p in bad.items()]
        lines += ["", f"Expected in each repository: its own `{WORKFLOW}`, active; default setup off; "
                  f"for every language an analysis on the default branch younger than {MAX_AGE_DAYS} days."]
    return "\n".join(lines)


def main() -> int:
    now = datetime.now(timezone.utc)
    try:
        repos = repositories(gh)
    except (ApiError, OSError) as e:
        print(f"The repository list could not be read ({e}).")
        return 2
    if not repos:
        print("The repository list is empty.")
        return 2
    results = {name: check(gh, name, branch, now) for name, branch in repos}
    print(report(results))
    return 1 if any(results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
