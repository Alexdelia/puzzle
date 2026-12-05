#!/usr/bin/env bash

[[ "${BASH_SOURCE[0]}" == "$0" ]] && { printf "source it:\n. %s\n" "$0" >&2; exit 1; }

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

day_dir="$root/y$(date +%Y)/d$(date +%d)"

mkdir -p "$day_dir"

[[ -z "$(ls -A "$day_dir")" ]] && cp "$root/template.py" "$day_dir/p.py"

cd "$day_dir" || return

unset root day_dir
