#!/usr/bin/env python3
"""archive_track.py - close a track: move it to archived_tracks/, drop it from
tracks.md and add a one-line entry to history.md."""
import argparse, os, re, sys


def strip_track_entry(lines, filename):
    """Drop the track's bullet from tracks.md, plus its indented continuation lines.

    Matches the exact link target (tracks/<filename>) so 01_x.md never matches 101_x.md.
    """
    needle = f"tracks/{filename})"
    out, skipping = [], False
    for line in lines:
        if skipping:
            if line.strip() and line[:1] in (" ", "\t"):
                continue
            skipping = False
        if needle in line:
            skipping = True
            continue
        out.append(line)
    return out


def restore_none(lines):
    """Put 'None.' back under any '## ' section that has been emptied."""
    out = []
    for i, line in enumerate(lines):
        out.append(line)
        if line.startswith("## "):
            rest = []
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    break
                rest.append(nxt)
            if not any(r.strip() for r in rest):
                out.append("\nNone.\n")
    return out


def main():
    parser = argparse.ArgumentParser(description="Archive a closed track.")
    parser.add_argument("track_file", help="Path to the track file in context/tracks/")
    parser.add_argument("--summary", "-s", default="", help="One line for history.md")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="Report what would change and write nothing")
    parser.add_argument("--force", action="store_true",
                        help="Overwrite an existing file in archived_tracks/")
    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    track_path = os.path.abspath(args.track_file)
    if not os.path.isfile(track_path):
        sys.exit(f"Error: track file not found: {track_path}")

    filename = os.path.basename(track_path)
    ctx = os.path.join(repo_root, "context")
    archived_dir = os.path.join(ctx, "archived_tracks")
    tracks_md = os.path.join(ctx, "tracks.md")
    history_md = os.path.join(ctx, "history.md")
    dest_path = os.path.join(archived_dir, filename)

    if os.path.exists(dest_path) and not args.force:
        sys.exit(f"Error: {dest_path} already exists. Re-run with --force to overwrite.")

    with open(track_path, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r"^#\s*Track(?:\s+\d+)?:\s*(.+)$", content, re.MULTILINE)
    title = m.group(1).strip() if m else filename[:-3]
    content = re.sub(r"^Status:\s*.*$", "Status: closed", content, count=1, flags=re.MULTILINE)

    lines, new_tracks = [], None
    if os.path.isfile(tracks_md):
        with open(tracks_md, "r", encoding="utf-8") as f:
            lines = f.readlines()
        kept = strip_track_entry(lines, filename)
        if len(kept) != len(lines):
            new_tracks = restore_none(kept)
        else:
            print(f"Warning: no entry for {filename} found in tracks.md")

    new_hist = None
    if os.path.isfile(history_md):
        with open(history_md, "r", encoding="utf-8") as f:
            hist = f.read()
        summary = " ".join((args.summary or "closed").split())
        entry = f"- **{title}**: {summary} ([detail](./archived_tracks/{filename}))\n"
        marker = "## Closed tracks"
        if marker in hist:
            head, tail = hist.split(marker, 1)
            new_hist = head + marker + "\n\n" + entry + tail.lstrip("\n")
        else:
            new_hist = hist.rstrip("\n") + "\n\n" + marker + "\n\n" + entry

    if args.dry_run:
        print(f"[dry-run] archive: {filename} -> context/archived_tracks/{filename}")
        print(f"[dry-run] delete:  {track_path}")
        if new_tracks is not None:
            print("[dry-run] tracks.md: drop the entry")
        if new_hist is not None:
            print(f"[dry-run] history.md: add a line for {title}")
        return

    os.makedirs(archived_dir, exist_ok=True)
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(content)
    os.remove(track_path)
    print(f"Archived: {filename}")

    if new_tracks is not None:
        with open(tracks_md, "w", encoding="utf-8") as f:
            f.writelines(new_tracks)
        print("Updated: tracks.md")

    if new_hist is not None:
        with open(history_md, "w", encoding="utf-8") as f:
            f.write(new_hist)
        print("Updated: history.md")


if __name__ == "__main__":
    main()
