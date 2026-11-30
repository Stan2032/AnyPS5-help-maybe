#!/bin/bash
# function_sizes.sh MODULE.spv [STORE_PAGES]
# Optimizes the module with its DontInline functions kept and prints each function's instruction count.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
spirv-opt --set-spec-const-default-value "8239:${2:-0}" --freeze-spec-const -O "$1" -o "$tmp/o.spv"
spirv-dis --raw-id "$tmp/o.spv" | awk '
/OpName/ { gsub(/"/, "", $3); name[$2] = $3 }
/OpFunction / { fn = $1; count = 0; next }
/OpFunctionEnd/ { size[fn] = count; next }
fn != "" && /^ *%|^ *Op/ { count++ }
END { for (f in size) { n = (f in name) ? name[f] : f; printf "%7d %s\n", size[f], n; total += size[f] } printf "%7d TOTAL\n", total }' | sort -rn
