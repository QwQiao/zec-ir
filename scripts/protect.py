#!/usr/bin/env python3
"""Fail if a commit changes or deletes lines that robustus wrote.

Owner rule (28 Dec 2026): wording from robustus's pull requests is never changed
by Claude or any automated process, anywhere on the site. If such a line looks
wrong or stale, report it (or open a PR for a person to decide); don't edit it.

Usage:
  python3 scripts/protect.py                 # unpushed commits (origin/main..HEAD) + uncommitted changes
  python3 scripts/protect.py BASE HEAD       # every commit in BASE..HEAD (used by CI)

Skipped: commits authored by robustus himself, merge commits (merging his PRs),
commits that reached main through a pull request robustus approved or merged
(the daily task proposes updates to his stale lines that way, for his review),
and commits whose message carries the trailer 'Protected-edit: approved by <name>'
(only a person may add it, after robustus or the owner agreed to that edit).
"""
import json, os, re, subprocess, sys

PROTECTED = re.compile(r"dan mcardle|danmc4000@|robustus", re.I)
TRAILER = re.compile(r"^Protected-edit: approved by \S", re.M)


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


REPO = os.environ.get("GITHUB_REPOSITORY", "zecdesk/zecdesk")


def robustus_ok(sha):
    """True if this commit came in through a PR that robustus approved or merged."""
    try:
        prs = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/commits/{sha}/pulls"],
                                        capture_output=True, text=True, check=True).stdout)
        for pr in prs:
            if not pr.get("merged_at"):
                continue
            full = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/pulls/{pr['number']}"],
                                             capture_output=True, text=True, check=True).stdout)
            if (full.get("merged_by") or {}).get("login", "").lower() == "robustus":
                return True
            reviews = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/pulls/{pr['number']}/reviews"],
                                                capture_output=True, text=True, check=True).stdout)
            if any(r["user"]["login"].lower() == "robustus" and r["state"] == "APPROVED" for r in reviews):
                return True
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError):
        pass
    return False


def removed_ranges(diff):
    """Yield (file, start, count) of old-side lines each hunk removes or replaces."""
    f = None
    for line in diff.splitlines():
        if line.startswith("--- "):
            f = line[6:] if line.startswith("--- a/") else None
        m = re.match(r"@@ -(\d+)(?:,(\d+))? \+", line)
        if m and f:
            start, count = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
            if count:
                yield f, start, count


def protected_hits(base, diff):
    hits = []
    for f, start, count in removed_ranges(diff):
        try:
            blame = git("blame", "--line-porcelain", "-L", f"{start},+{count}", base, "--", f)
        except subprocess.CalledProcessError:
            continue
        author = mail = ""
        n = start
        for b in blame.splitlines():
            if b.startswith("author "):
                author = b[7:]
            elif b.startswith("author-mail "):
                mail = b[12:]
            elif b.startswith("\t"):
                if PROTECTED.search(author) or PROTECTED.search(mail):
                    hits.append(f"{f}:{n}: {b[1:].strip()[:140]}")
                n += 1
    return hits


def main():
    args = sys.argv[1:]
    fails = []
    if len(args) == 2:
        rng, worktree = f"{args[0]}..{args[1]}", False
    else:
        git("fetch", "-q", "origin", "main")
        rng, worktree = "origin/main..HEAD", True
    for c in git("rev-list", "--reverse", "--no-merges", rng).split():
        info = git("show", "-s", "--format=%an <%ae>%n%B", c)
        if PROTECTED.search(info.splitlines()[0]) or TRAILER.search(info):
            continue
        hits = protected_hits(f"{c}^", git("diff", "-U0", f"{c}^", c))
        if hits and not robustus_ok(c):
            fails += [f"{c[:8]} {h}" for h in hits]
    if worktree:
        fails += [f"uncommitted {h}" for h in protected_hits("HEAD", git("diff", "-U0", "HEAD"))]
    if fails:
        print("PROTECTED: these lines were written by robustus and must not be changed (owner rule, 28 Dec 2026):")
        print("\n".join(fails))
        print("Undo those edits. If one is factually wrong, report it or open a PR; a person decides.")
        sys.exit(1)
    print("protect: ok (no robustus lines changed)")


if __name__ == "__main__":
    main()
