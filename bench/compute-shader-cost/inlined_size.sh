#!/bin/bash
# inlined_size.sh MODULE.spv [STORE_PAGES]
# Approximates what a driver compiles: clears DontInline, freezes the StorePages specialization constant (8239)
# to STORE_PAGES (default 0), runs spirv-opt -O, and prints the instruction count.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -I "$here/clear_dont_inline.py" "$1" "$tmp/ni.spv" > /dev/null
spirv-opt --set-spec-const-default-value "8239:${2:-0}" --freeze-spec-const -O "$tmp/ni.spv" -o "$tmp/o.spv"
spirv-dis "$tmp/o.spv" | grep -cE "^\s*(%[A-Za-z0-9_]+ = )?Op"
