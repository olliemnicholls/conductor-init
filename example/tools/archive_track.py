#!/usr/bin/env python3
"""archive_track.py - Conductor track archiving automation."""
import argparse, os, re, sys

def strip_track_entry(lines, filename, title):
    """Drop the track's bullet from tracks.md, plus its indented continuation lines.

    Bullets span two lines - the link on the first, complexity and description
    indented on the second - so matching the first line alone orphans the
    description.
    """
    out, skipping = [], False
    for line in lines:
        if skipping:
            if line.strip() and line[:1] in (" ", "\t"):
                continue
            skipping = False
        if filename in line or (title and f"**{title}**" in line):
            skipping = True
            continue
        out.append(line)
    return out

def main():
    parser = argparse.ArgumentParser(description="Archive a completed conductor track.")
    parser.add_argument("track_file", help="Path to track file in conductor/tracks/")
    parser.add_argument("--summary", "-s", help="Summary for history.md", default="")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="Report what would change and write nothing")
    parser.add_argument("--force", action="store_true",
                        help="Overwrite an existing file in archived-tracks/")
    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    track_path = os.path.abspath(args.track_file)
    if not os.path.isfile(track_path):
        sys.exit(f"Error: Track file not found: {track_path}")

    filename = os.path.basename(track_path)
    archived_dir = os.path.join(repo_root, "conductor", "archived-tracks")
    tracks_md = os.path.join(repo_root, "conductor", "tracks.md")
    history_md = os.path.join(repo_root, "conductor", "history.md")
    dest_path = os.path.join(archived_dir, filename)

    if os.path.exists(dest_path) and not args.force:
        sys.exit(f"Error: {dest_path} already exists. Re-run with --force to overwrite.")

    with open(track_path, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r"^#\s*Track:\s*(.+)$", content, re.MULTILINE)
    title = m.group(1).strip() if m else filename.replace(".md", "")
    content = re.sub(r"^Status:\s*.*$", "Status: done", content, count=1, flags=re.MULTILINE)

    lines, new_tracks = [], None
    if os.path.isfile(tracks_md):
        with open(tracks_md, "r", encoding="utf-8") as f:
            lines = f.readlines()
        kept = strip_track_entry(lines, filename, title)
        if len(kept) != len(lines):
            new_tracks = kept
        else:
            print(f"Warning: no entry for {filename} found in tracks.md")

    new_hist = None
    if os.path.isfile(history_md):
        with open(history_md, "r", encoding="utf-8") as f:
            hist = f.read()
        summary = args.summary or "Completed track writeup."
        entry = f"\n## Track: {title}\n\nArchived: [`archived-tracks/{filename}`](./archived-tracks/{filename})\n\n{summary}\n"
        parts = hist.split("## ", 1)
        new_hist = (parts[0].rstrip() + "\n" + entry + "\n## " + parts[1]) if len(parts) == 2 else hist + entry

    if args.dry_run:
        print(f"[dry-run] archive: {filename} -> conductor/archived-tracks/{filename}")
        print(f"[dry-run] delete:  {track_path}")
        if new_tracks is not None:
            print(f"[dry-run] tracks.md: drop {len(lines) - len(new_tracks)} line(s)")
        if new_hist is not None:
            print(f"[dry-run] history.md: add entry titled {title}")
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
