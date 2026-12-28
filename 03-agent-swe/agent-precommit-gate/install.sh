#!/bin/sh
set -eu
src=$(CDPATH= cd "$(dirname "$0")" && pwd)/pre-commit
git rev-parse --show-toplevel >/dev/null
if git config --get core.hooksPath >/dev/null; then
    echo 'Existing core.hooksPath: integrate manually.' >&2
    exit 1
fi
dir=$(git rev-parse --git-path hooks)
mkdir -p "$dir"
hook=$dir/pre-commit
if [ -e "$hook" ] || [ -L "$hook" ]; then
    echo 'Existing pre-commit hook: refusing to replace.' >&2
    exit 1
fi
(set -C; cat "$src" > "$hook")
chmod +x "$hook"
printf 'Installed %s\n' "$hook"
