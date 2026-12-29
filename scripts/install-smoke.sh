#!/usr/bin/env bash
# Installs gvbt in a throwaway venv and runs the installed command from another folder, which proves that the
# package carries its locales. It builds from a copy, so the tree gets no build/ or *.egg-info.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/copy" "$tmp/home" "$tmp/elsewhere"
cp -R "$root/pyproject.toml" "$root/LICENSE" "$root/src" "$tmp/copy/"
find "$tmp/copy" \( -name '*.egg-info' -o -name __pycache__ \) -prune -exec rm -rf {} +

python3 -m venv "$tmp/venv"
"$tmp/venv/bin/pip" install --quiet --disable-pip-version-check "$tmp/copy"

cd "$tmp/elsewhere"
unset PYTHONPATH GVBT_LANG
export GVBT_HOME="$tmp/home" LC_ALL=C

version="$("$tmp/venv/bin/gvbt" --version)"
echo "$version"
case "$version" in
  "gvbt "*) ;;
  *) echo "install-smoke: unexpected version output" >&2; exit 1 ;;
esac
output="$("$tmp/venv/bin/gvbt" --lang es config)"
echo "$output"
case "$output" in
  *"Carpeta de gvbt: $tmp/home"*) ;;
  *) echo "install-smoke: the Spanish text is missing" >&2; exit 1 ;;
esac
echo "install-smoke: ok"
