#!/usr/bin/env bash
# Symlink conductor_init and agy_headless into ~/.local/bin, then check the
# things that actually go wrong: python3 missing, the bin dir not on PATH, and
# agy not installed.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${CONDUCTOR_BIN_DIR:-$HOME/.local/bin}"

mkdir -p "$TARGET"

link() {
  local src="$1" name="$2"
  if [ -e "$TARGET/$name" ] && [ ! -L "$TARGET/$name" ]; then
    echo "  skip  $name  (real file already at $TARGET/$name - not overwriting)"
    return
  fi
  chmod +x "$src"
  ln -sfn "$src" "$TARGET/$name"
  echo "  link  $name -> $src"
}

echo "Installing into $TARGET"
link "$REPO/conductor_init" conductor_init
link "$REPO/bin/agy_headless" agy_headless
echo

if command -v python3 >/dev/null 2>&1; then
  echo "  ok    python3 $(python3 -V 2>&1 | awk '{print $2}')"
else
  echo "  FAIL  python3 not found - both tools need it"
fi

case ":$PATH:" in
  *":$TARGET:"*)
    echo "  ok    $TARGET is on PATH"
    ;;
  *)
    echo "  WARN  $TARGET is not on PATH. Add to your shell rc:"
    echo "            export PATH=\"$TARGET:\$PATH\""
    ;;
esac

if command -v agy >/dev/null 2>&1; then
  echo "  ok    agy at $(command -v agy)"
else
  echo "  WARN  agy (Antigravity CLI) not found."
  echo "        conductor_init itself works without it, but the Phase 0 and"
  echo "        Phase F review gates call agy_headless, which shells out to agy."
fi

echo
echo "Done. Start with:  conductor_init --help"
