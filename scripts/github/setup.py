#!/usr/bin/env python3
# ruff: noqa: S603, S607 - runs the trusted `gh` CLI with arguments built here
"""Create BidLive's labels, milestones, 38 issues and Projects board (fields + views).

Idempotent: rerunning updates issue bodies and board fields instead of duplicating.

    gh auth login                 # classic OAuth login; needs scopes: repo, project
    gh auth refresh -s project    # add the project scope if missing
    python3 scripts/github/setup.py --owner BravoClassic --repo BidLive

Run it on the new repository BEFORE opening any pull request, so the issues get
numbers #1–#38 and match the planning numbers used in the docs.

Needs only the GitHub CLI and Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from backlog import COMMON_DOD, COMPONENTS, ISSUES, MILESTONES, SPRINTS  # noqa: E402
from resources import R  # noqa: E402

LABELS = {
    "backend": ("1d76db", "FastAPI, services, persistence"),
    "frontend": ("5319e7", "Next.js UI"),
    "database": ("0e8a16", "Schema, migrations, queries"),
    "websocket": ("fbca04", "Real-time connections and events"),
    "concurrency": ("d93f0b", "Races, locking, transactions"),
    "distributed-systems": ("b60205", "Multi-instance behaviour"),
    "security": ("8b0000", "AuthN/AuthZ, validation, hardening"),
    "testing": ("0052cc", "Test suites"),
    "performance": ("c2e0c6", "Benchmarks and optimization"),
    "infrastructure": ("006b75", "Tooling, Docker, CI, deploy"),
    "documentation": ("c5def5", "Docs and ADRs"),
    "bug": ("d73a4a", "Something isn't working"),
    "enhancement": ("a2eeef", "Improvement or extension"),
    "learning": ("f9d0c4", "Core learning objective"),
    "P0-critical": ("b60205", "MVP"),
    "P1-high": ("d93f0b", "After the MVP works"),
    "P2-optional": ("fbca04", "Optional extension"),
}
PRIORITY_LABEL = {"P0": "P0-critical", "P1": "P1-high", "P2": "P2-optional"}
STATUSES = ["Backlog", "Ready", "In Progress", "In Review", "Done"]
BOARD = "BidLive — Real-Time Auction Platform"


def gh(*args: str, check: bool = True, input_: str | None = None) -> str:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, input=input_)
    if check and proc.returncode != 0:
        raise SystemExit(f"gh {' '.join(args[:4])} … failed:\n{proc.stderr.strip()}")
    return proc.stdout


def api_json(path: str) -> list | dict:
    """GET with pagination; lists from every page are concatenated."""
    out = gh("api", "--paginate", "--slurp", path)
    data = json.loads(out)
    if isinstance(data, list) and data and isinstance(data[0], list):
        return [x for page in data for x in page]
    return data[0] if isinstance(data, list) and len(data) == 1 else data


def api_send(method: str, path: str, payload: dict) -> dict:
    return json.loads(gh("api", "-X", method, path, "--input", "-", input_=json.dumps(payload)) or "{}")


def graphql(query: str, **variables: object) -> dict:
    args = ["api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        args += ["-F" if isinstance(v, int) else "-f", f"{k}={v}"]
    return json.loads(gh(*args))["data"]


def render(issue: dict, numbers: dict[int, int], assignee: str) -> str:
    deps = ", ".join(f"#{numbers[d]}" for d in issue["deps"]) or "None — can start immediately"
    res = [f"- [{R[k][0]}]({R[k][1]})" for k in issue["res"]] or ["- (none specific)"]
    out = [
        "## Objective", issue["objective"], "",
        "## Business context", issue["business"], "",
        "## Learning objectives", *[f"- {x}" for x in issue["learning"]], "",
        "## Technical background", issue["background"], "",
        "## Dependencies", deps, "",
        "## Implementation requirements", *[f"- {x}" for x in issue["req"]], "",
        "## Suggested implementation approach",
        "*Guidance only. You write the implementation; ask for hints, not solutions.*",
        *[f"{i}. {x}" for i, x in enumerate(issue["approach"], 1)], "",
        "## Relevant files", *[f"- `{x}`" for x in issue["files"]], "",
        "## Edge cases", *[f"- {x}" for x in issue["edge"]], "",
        "## Testing requirements", *[f"- {x}" for x in issue["testing"]], "",
        "## Acceptance criteria", *[f"- [ ] {x}" for x in issue["ac"]], "",
        "## Learning resources", *res, "",
        "## Engineering considerations", *[f"- {x}" for x in issue["eng"]], "",
        "## Estimated effort", f"{issue['effort']} h (planning estimate — track actuals in the PR)", "",
        "## Difficulty", issue["diff"], "",
        "## Definition of done", *[f"- [ ] {x}" for x in COMMON_DOD], "",
        "---",
        f"Priority **{issue['p']}** · Milestone **{issue['m']}. {MILESTONES[issue['m'] - 1][0]}** · "
        f"Component **{issue['comp']}** · Sprint **{issue['sprint']}** · Assignee @{assignee}",
    ]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", default="BravoClassic")
    ap.add_argument("--repo", default="BidLive")
    ap.add_argument("--skip-board", action="store_true", help="only labels, milestones, issues")
    args = ap.parse_args()
    repo = f"{args.owner}/{args.repo}"

    me = json.loads(gh("api", "user"))
    login, user_id = me["login"], me["id"]
    if login.lower() != args.owner.lower():
        raise SystemExit(f"gh is signed in as {login!r}, not {args.owner!r}. Run `gh auth login`.")
    print(f"✓ authenticated as {login} (id {user_id})")

    # Labels, milestones and issues use the REST API only, so this part also works in
    # environments where GraphQL is unavailable.
    have_labels = {lb["name"] for lb in api_json(f"repos/{repo}/labels?per_page=100")}
    for name, (color, desc) in LABELS.items():
        payload = {"name": name, "color": color, "description": desc}
        if name in have_labels:
            api_send("PATCH", f"repos/{repo}/labels/{name}", payload)
        else:
            api_send("POST", f"repos/{repo}/labels", payload)
    print(f"✓ {len(LABELS)} labels")

    existing = {m["title"]: m["number"] for m in api_json(f"repos/{repo}/milestones?state=all&per_page=100")}
    for title, desc in MILESTONES:
        if title not in existing:
            existing[title] = api_send("POST", f"repos/{repo}/milestones",
                                       {"title": title, "description": desc})["number"]
    print(f"✓ {len(MILESTONES)} milestones")

    current = {i["title"]: i["number"] for i in api_json(f"repos/{repo}/issues?state=all&per_page=100")
               if "pull_request" not in i}
    numbers: dict[int, int] = {}
    for issue in ISSUES:  # create in planning order so a fresh repo gets #1–#38
        if issue["title"] in current:
            numbers[issue["n"]] = current[issue["title"]]
            continue
        created = api_send("POST", f"repos/{repo}/issues", {
            "title": issue["title"], "body": "(drafting…)",
            "milestone": existing[MILESTONES[issue["m"] - 1][0]],
            "labels": [*issue["labels"], PRIORITY_LABEL[issue["p"]]], "assignees": [login],
        })
        numbers[issue["n"]] = created["number"]
    for issue in ISSUES:
        api_send("PATCH", f"repos/{repo}/issues/{numbers[issue['n']]}",
                 {"body": render(issue, numbers, login)})
    mismatched = [n for n, num in numbers.items() if n != num]
    print(f"✓ {len(ISSUES)} issues" + (f" (numbering differs for {mismatched})" if mismatched else " (#1–#38)"))

    ids = {n: json.loads(gh("api", f"repos/{repo}/issues/{num}"))["id"] for n, num in numbers.items()}
    linked = sum(
        subprocess.run(["gh", "api", "-X", "POST",
                        f"repos/{repo}/issues/{numbers[i['n']]}/dependencies/blocked_by",
                        "-F", f"issue_id={ids[d]}"], capture_output=True).returncode == 0
        for i in ISSUES for d in i["deps"])
    print(f"✓ {linked} native 'blocked by' links (dependencies are also listed in each body)")

    if args.skip_board:
        return

    projects = json.loads(gh("project", "list", "--owner", login, "--format", "json", "--limit", "100"))
    project = next((p for p in projects["projects"] if p["title"] == BOARD), None) or json.loads(
        gh("project", "create", "--owner", login, "--title", BOARD, "--format", "json"))
    pnum = project["number"]
    gh("project", "link", str(pnum), "--owner", login, "--repo", repo, check=False)
    project_id = json.loads(gh("project", "view", str(pnum), "--owner", login, "--format", "json"))["id"]

    def fields() -> dict[str, dict]:
        data = json.loads(gh("project", "field-list", str(pnum), "--owner", login,
                             "--format", "json", "--limit", "100"))
        return {f["name"]: f for f in data["fields"]}

    f = fields()
    if [o["name"] for o in f["Status"].get("options", [])] != STATUSES:
        opts = ",".join(f'{{name:"{s}",color:GRAY,description:""}}' for s in STATUSES)
        graphql("mutation($id:ID!){updateProjectV2Field(input:{fieldId:$id,singleSelectOptions:["
                + opts + "]}){projectV2Field{... on ProjectV2SingleSelectField{id}}}}",
                id=f["Status"]["id"])
    wanted = [
        ("Priority", "SINGLE_SELECT", "P0,P1,P2"),
        ("Component", "SINGLE_SELECT", ",".join(COMPONENTS)),
        ("Sprint", "SINGLE_SELECT", ",".join(SPRINTS)),
        ("Difficulty", "SINGLE_SELECT", "Beginner,Intermediate,Advanced"),
        ("Estimated effort", "NUMBER", None),
        ("Learning objective", "TEXT", None),
    ]
    for name, kind, options in wanted:
        if name not in f:
            extra = ["--single-select-options", options] if options else []
            gh("project", "field-create", str(pnum), "--owner", login, "--name", name,
               "--data-type", kind, *extra)
    f = fields()

    def opt(field: str, value: str) -> str:
        return next(o["id"] for o in f[field]["options"] if o["name"] == value)

    states = {i["number"]: i["state"] for i in json.loads(
        gh("issue", "list", "-R", repo, "--state", "all", "--limit", "500", "--json", "number,state"))}
    for issue in ISSUES:
        num = numbers[issue["n"]]
        item = json.loads(gh("project", "item-add", str(pnum), "--owner", login, "--url",
                             f"https://github.com/{repo}/issues/{num}", "--format", "json"))
        base = ["project", "item-edit", "--id", item["id"], "--project-id", project_id]
        status = "Done" if states.get(num) == "CLOSED" else ("Ready" if not issue["deps"] else "Backlog")
        for field, value in [("Status", status), ("Priority", issue["p"]), ("Component", issue["comp"]),
                             ("Sprint", issue["sprint"]), ("Difficulty", issue["diff"])]:
            gh(*base, "--field-id", f[field]["id"], "--single-select-option-id", opt(field, value))
        gh(*base, "--field-id", f["Estimated effort"]["id"], "--number", str(issue["effort"]))
        gh(*base, "--field-id", f["Learning objective"]["id"], "--text", issue["lo"])
    print(f"✓ board '{BOARD}' (#{pnum}): {len(ISSUES)} items with all fields")

    # Views (REST API; works with gh's OAuth token, not fine-grained PATs) ----------
    rest_fields = {x["name"]: x["id"] for x in json.loads(
        gh("api", f"users/{login}/projectsV2/{pnum}/fields?per_page=100"))}
    have = {v["name"] for v in graphql(
        "query($id:ID!){node(id:$id){... on ProjectV2{views(first:50){nodes{name}}}}}",
        id=project_id)["node"]["views"]["nodes"]}
    views = [
        {"name": "Kanban", "layout": "board", "vertical_group_by": [rest_fields["Status"]]},
        {"name": "Weekend MVP (P0)", "layout": "table", "filter": "priority:P0",
         "group_by": [rest_fields["Status"]]},
        {"name": "Engineering backlog", "layout": "table", "filter": "status:Backlog,Ready",
         "sort_by": [[rest_fields["Priority"], "asc"]]},
        {"name": "Milestone roadmap", "layout": "table", "group_by": [rest_fields["Milestone"]]}
        if "Milestone" in rest_fields else {"name": "Milestone roadmap", "layout": "table"},
        {"name": "My assigned issues", "layout": "table", "filter": "assignee:@me -status:Done"},
    ]
    made, failed = 0, []
    for view in views:
        if view["name"] in have:
            continue
        proc = subprocess.run(["gh", "api", "-X", "POST", f"users/{user_id}/projectsV2/{pnum}/views",
                               "--input", "-"], input=json.dumps(view), capture_output=True, text=True)
        if proc.returncode == 0:
            made += 1
        else:
            failed.append(view["name"])
    print(f"✓ {made} views created" + (f"; create manually: {failed}" if failed else ""))
    print(f"  https://github.com/users/{login}/projects/{pnum}")


if __name__ == "__main__":
    main()
