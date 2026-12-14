#!/usr/bin/env python3
"""check_context.py - lint the context/ directory. Exit 1 if anything FAILs.

Checks: snake_case names, current_status.md under 150 words, dead relative links,
tracks.md matching tracks/, unfilled stubs, and the git branch matching tracks.md.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CTX = os.path.join(ROOT, "context")
MAX_STATUS_WORDS = 150
MAX_STRUCTURE_WORDS = 300
fails, warns = [], []


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def words(path):
    """Word count excluding headings and HTML comments."""
    text = re.sub(r"<!--.*?-->", "", read(path), flags=re.S)
    return sum(len(l.split()) for l in text.splitlines() if not l.startswith("#"))


def md_files():
    for d, _, fs in os.walk(CTX):
        for f in fs:
            if f.endswith(".md"):
                yield os.path.join(d, f)


if not os.path.isdir(CTX):
    sys.exit("FAIL: no context/ directory")

# 1. snake_case names
for d, dirs, fs in os.walk(CTX):
    for n in dirs + fs:
        if "-" in n:
            fails.append(f"name has a hyphen (use snake_case): {os.path.relpath(os.path.join(d, n), ROOT)}")

# 2. word caps
status = os.path.join(CTX, "current_status.md")
if os.path.isfile(status) and words(status) > MAX_STATUS_WORDS:
    fails.append(f"current_status.md is {words(status)} words (limit {MAX_STATUS_WORDS})")
structure = os.path.join(CTX, "file_structure.md")
if os.path.isfile(structure) and words(structure) > MAX_STRUCTURE_WORDS:
    warns.append(f"file_structure.md is {words(structure)} words (aim for under {MAX_STRUCTURE_WORDS})")

# 3. dead relative links (superseded/ is provenance and may point at old names)
link_re = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
for path in md_files():
    if os.sep + "superseded" + os.sep in path:
        continue
    for target in link_re.findall(read(path)):
        if re.match(r"[a-z]+:", target):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), target))):
            fails.append(f"dead link in {os.path.relpath(path, ROOT)}: {target}")

# 4. tracks.md vs tracks/
tracks_md = os.path.join(CTX, "tracks.md")
tracks_dir = os.path.join(CTX, "tracks")
open_stems = []
if os.path.isfile(tracks_md):
    body = read(tracks_md)
    listed = set(re.findall(r"tracks/([A-Za-z0-9_]+\.md)\)", body))
    open_stems = re.findall(r"^- \[x\].*?tracks/([A-Za-z0-9_]+)\.md\)", body, re.M)
    for f in sorted(listed):
        if not os.path.isfile(os.path.join(tracks_dir, f)):
            fails.append(f"tracks.md lists tracks/{f}, which does not exist")
    if os.path.isdir(tracks_dir):
        for f in sorted(os.listdir(tracks_dir)):
            if f.endswith(".md") and not f.startswith("_") and f not in listed:
                warns.append(f"tracks/{f} is not listed in tracks.md")

# 5. unfilled stubs in the top-level context files
stub_re = re.compile(r"\((?:Specify|Explain|One paragraph|Non-goal \d|Rule \d|the test command|version\)|tool\)|list\)|command\))")
for f in sorted(os.listdir(CTX)):
    p = os.path.join(CTX, f)
    if f.endswith(".md") and os.path.isfile(p) and stub_re.search(read(p)):
        warns.append(f"{f} still has unfilled stubs")

# 6. branch vs tracks.md
try:
    branch = subprocess.run(["git", "-C", ROOT, "branch", "--show-current"],
                            capture_output=True, text=True).stdout.strip()
except OSError:
    branch = ""
if branch.startswith("track_") and branch[len("track_"):] not in open_stems:
    warns.append(f"on branch {branch}, but tracks.md does not list that track as open")

for m in fails:
    print("FAIL:", m)
for m in warns:
    print("WARN:", m)
if not fails and not warns:
    print("ok: context/ is consistent")
sys.exit(1 if fails else 0)
