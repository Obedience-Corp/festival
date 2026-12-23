#!/usr/bin/env python3
"""Promote verified registered releases through signed, checked marketplace PRs."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

REPO = "Obedience-Corp/marketplace"
PACKAGES = ("camp-app", "festival", "festival-app", "obey-voice")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z")
REQUIRED_CHECK_IN_PROGRESS = re.compile(r'Required status check "[^"]+" is in progress\.?')


def run(*args, cwd=None):
    if args[0] == "git":
        args = ("git", "-c", "credential.helper=", "-c", "credential.https://github.com.helper=!gh auth git-credential", *args[1:])
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def gh_json(*args):
    return json.loads(run("gh", *args))


def version_tuple(value):
    if not VERSION.fullmatch(value):
        raise ValueError(f"invalid stable version {value!r}")
    return tuple(map(int, value.split(".")))


def catalog_version(root, package):
    doc = json.loads((root / f"packages/obedience-corp/{package}/obey-package.json").read_text())
    if doc["id"] != f"obedience-corp/{package}":
        raise ValueError("catalog identity mismatch")
    return max((r["version"] for r in doc["releases"] if r["channel"] == "stable"), key=version_tuple)


def generated_payload(root, package):
    allowed = {f"packages/obedience-corp/{package}/obey-package.json", "index.json", "obey-marketplace.json"}
    changed = set(run("git", "diff", "--name-only", cwd=root).splitlines())
    # A package's first publication creates its manifest; git diff never lists untracked files.
    changed |= set(run("git", "ls-files", "--others", "--exclude-standard", cwd=root).splitlines())
    if not changed <= allowed:
        raise ValueError(f"preparation changed unexpected files: {sorted(changed - allowed)}")
    return {path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in changed}


def discard_prepared_files(root):
    """Drop this disposable clone's prepared files, including a new untracked manifest."""
    run("git", "reset", "--hard", "HEAD", cwd=root)
    # git reset never removes untracked files; a first publication's manifest would block
    # the detached checkouts of the signed branch and of main.
    run("git", "clean", "-fdq", "--", "packages/", cwd=root)


def validate_candidate(root, base, expected):
    changed = set(run("git", "diff", "--name-only", f"{base}...HEAD", cwd=root).splitlines())
    allowed = set(expected) | {path + ".sig" for path in expected}
    if not changed <= allowed:
        raise ValueError(f"release PR contains non-generated changes: {sorted(changed - allowed)}")
    for path, digest in expected.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"release PR changed the prepared payload: {path}")


def verify_check_state(checks):
    # The branch protection also enforces the required check's GitHub App ID.
    # Never treat an empty/missing run or a check on a previous SHA as success.
    # The signed head carries one verify per check suite: the approved
    # pull_request run and the signing workflow's Metadata dispatch. GitHub
    # refuses the merge while any of them is running, and check-run IDs do not
    # follow run order, so every one must have finished green.
    relevant = [c for c in checks if c.get("name") == "verify" and c.get("app", {}).get("id") == 15368]
    if not relevant or any(c.get("status") != "completed" for c in relevant):
        return "pending"
    return "success" if all(c.get("conclusion") == "success" for c in relevant) else "failed"


def required_check_in_progress(error):
    """Report whether a failed merge call is GitHub holding a required check that is still running."""
    try:
        body = json.loads(error.output or "")
    except (TypeError, ValueError):
        return False
    return (isinstance(body, dict) and str(body.get("status")) == "405" and
            bool(REQUIRED_CHECK_IN_PROGRESS.fullmatch(body.get("message") or "")))


def pr_verification_run(runs, sha, branch, number):
    # A workflow_dispatch check on the same SHA does not satisfy GitHub's PR
    # protection. Require the actual Metadata pull_request run, from this repo.
    relevant = [r for r in runs if
                r.get("event") == "pull_request" and r.get("head_sha") == sha and
                r.get("path") == ".github/workflows/metadata.yml" and
                r.get("head_branch") == branch and
                r.get("head_repository", {}).get("full_name") == REPO and
                any(p.get("number") == number for p in r.get("pull_requests", []))]
    return max(relevant, key=lambda r: r["id"]) if relevant else None


def validate_signed_candidate(root, metadata, base, sha, expected):
    run("git", "fetch", "origin", sha, cwd=root)
    run("git", "checkout", "--detach", sha, cwd=root)
    validate_candidate(root, base, expected)
    print(run(str(metadata), "verify", cwd=root), flush=True)


def wait_and_merge(root, metadata, base, branch, number, expected, timeout=900):
    deadline = time.monotonic() + timeout
    last = None
    held = None
    approved = set()
    while time.monotonic() < deadline:
        pr = gh_json("api", f"repos/{REPO}/pulls/{number}")
        if pr.get("merged"):
            return
        if pr["state"] != "open" or pr["head"]["ref"] != branch or pr["head"]["repo"]["full_name"] != REPO or pr["base"]["ref"] != "main":
            raise RuntimeError("release PR identity/state changed")
        sha = pr["head"]["sha"]
        checks = gh_json("api", f"repos/{REPO}/commits/{sha}/check-runs?filter=latest&per_page=100")["check_runs"]
        state = verify_check_state(checks)
        runs = gh_json("api", f"repos/{REPO}/actions/workflows/metadata.yml/runs?event=pull_request&head_sha={sha}&per_page=100")["workflow_runs"]
        verification = pr_verification_run(runs, sha, branch, number)
        if verification and verification.get("conclusion") == "action_required":
            # GitHub may hold the signing bot's synchronize run for approval.
            # Approve only our exact, signed generated change, never arbitrary
            # PR code or workflow edits. The existing required job still runs.
            if verification["id"] not in approved:
                validate_signed_candidate(root, metadata, base, sha, expected)
                run("gh", "api", "--method", "POST", f"repos/{REPO}/actions/runs/{verification['id']}/approve")
                approved.add(verification["id"])
            state = "pending"
        elif not verification or verification.get("status") != "completed":
            state = "pending"
        elif verification.get("conclusion") != "success":
            state = "failed"
        if (sha, state) != last:
            print(f"{branch}: {sha[:12]} verification {state}", flush=True)
            last = (sha, state)
        if state == "success":
            validate_signed_candidate(root, metadata, base, sha, expected)
            # SHA is mandatory: a later signature/payload push must invalidate
            # this merge attempt. GitHub enforces protection; no admin bypass.
            try:
                result = gh_json("api", "--method", "PUT", f"repos/{REPO}/pulls/{number}/merge", "-f", f"sha={sha}", "-f", "merge_method=squash")
            except subprocess.CalledProcessError as error:
                # GitHub can still report a required check as running after the
                # check-run reads above, so that one refusal means wait. Every
                # other refusal (moved head, failing check, closed PR) is final.
                if not required_check_in_progress(error):
                    raise
                held = sha
                print(f"{branch}: {sha[:12]} merge held: GitHub still reports the required check in progress", flush=True)
                last = (sha, "held")
                time.sleep(5)
                continue
            if not result.get("merged"):
                raise RuntimeError(f"protected merge failed: {result.get('message')}")
            return
        if state == "failed":
            # The initial unsigned revision fails verification before signing.
            # A signed revision with a failed check is a real failure.
            run("git", "fetch", "origin", sha, cwd=root)
            run("git", "checkout", "--detach", sha, cwd=root)
            try:
                run(str(metadata), "verify", cwd=root)
            except subprocess.CalledProcessError:
                pass
            else:
                raise RuntimeError("signed release revision failed required verification")
        time.sleep(5)
    if held is not None and held == last[0]:
        raise TimeoutError(f"GitHub's required check on {held[:12]} never finished within {timeout}s, so the protected merge never ran: https://github.com/{REPO}/pull/{number}; rerun reconciliation")
    raise TimeoutError(f"signed promotion still pending: https://github.com/{REPO}/pull/{number}; rerun reconciliation")


def reconcile(package, version, validator):
    with tempfile.TemporaryDirectory(prefix="festival-marketplace-") as directory:
        work = Path(directory)
        root, metadata = work / "marketplace", work / "metadata"
        # gh's configured credential helper supplies the existing publish token;
        # credentials never appear in the remote URL or subprocess arguments.
        run("git", "clone", "--quiet", f"https://github.com/{REPO}.git", str(root))
        run("go", "build", "-o", str(metadata), "./tools/metadata", cwd=root)
        print(run(str(metadata), "verify", cwd=root), flush=True)
        base = run("git", "rev-parse", "HEAD", cwd=root)
        # The tool reports a package with no stable release yet as current: it exits 0 and
        # changes nothing, so the empty payload below ends the run without a PR.
        print(run(str(metadata), "reconcile", package, version, cwd=root), flush=True)
        expected = generated_payload(root, package)
        if not expected:
            print(f"{package}: marketplace is current", flush=True)
            return
        manifest = root / f"packages/obedience-corp/{package}/obey-package.json"
        print(run(str(validator), "validate", "--kind", "manifest", str(manifest)), flush=True)
        selected = catalog_version(root, package)
        # Include the base revision so a concurrently changed catalog can be
        # regenerated safely without force-pushing or overwriting a prior PR.
        branch = f"release/catalog-{package}-v{selected}-{base[:12]}"
        existing = gh_json("api", f"repos/{REPO}/pulls?state=all&head=Obedience-Corp:{branch}&base=main")
        if existing:
            pr = existing[0]
            if pr["state"] != "open" and not pr.get("merged_at"):
                raise RuntimeError(f"generated release PR was closed: {pr['html_url']}")
            number = pr["number"]
        else:
            remote = run("git", "ls-remote", "--heads", "origin", f"refs/heads/{branch}", cwd=root)
            if not remote:
                run("git", "switch", "-c", branch, cwd=root)
                run("git", "add", "--", *expected, cwd=root)
                run("git", "-c", "user.name=obey-release-bot", "-c", "user.email=release@obediencecorp.com", "commit", "-m", f"Publish {package} {selected} in the marketplace", cwd=root)
                run("git", "push", "origin", f"HEAD:refs/heads/{branch}", cwd=root)
            body = work / "pr.md"
            body.write_text(f"Publish verified public {package} {selected} through the existing signed marketplace.\n\nGenerated from marketplace {base}. Reconciliation merges only this prepared payload after the final signed revision passes the required verify check.\n")
            url = run("gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", branch, "--title", f"Publish {package} {selected} automatically", "--body-file", str(body))
            number = int(url.rsplit("/", 1)[1])
        # Drop only this disposable clone's generated files before inspecting the
        # existing signed branch. The prepared content is pinned by its hashes.
        discard_prepared_files(root)
        wait_and_merge(root, metadata, base, branch, number, expected)
        run("git", "fetch", "origin", "main", cwd=root)
        run("git", "checkout", "--detach", "origin/main", cwd=root)
        print(run(str(metadata), "verify", cwd=root), flush=True)
        actual = catalog_version(root, package)
        if version_tuple(actual) < version_tuple(selected):
            raise RuntimeError("public marketplace readback is older than promoted version")
        revision = run("git", "rev-parse", "HEAD", cwd=root)
        summary = f"{package} {selected} is available in signed marketplace {revision}; PR https://github.com/{REPO}/pull/{number}"
        print(summary, flush=True)
        if os.getenv("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as output:
                output.write(summary + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", choices=(*PACKAGES, "all"), default="all")
    parser.add_argument("--version", default="latest")
    parser.add_argument("--validator", type=Path, required=True)
    args = parser.parse_args()
    if args.version != "latest":
        version_tuple(args.version)
        if args.package == "all":
            parser.error("an exact version requires one package")
    validator = args.validator.resolve(strict=True)
    failures = []
    for package in PACKAGES if args.package == "all" else (args.package,):
        try:
            reconcile(package, args.version, validator)
        except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as error:
            print(f"{package}: publication failed: {error}", flush=True)
            failures.append(package)
    if failures:
        raise SystemExit("reconciliation failed for " + ", ".join(failures))


if __name__ == "__main__":
    main()
