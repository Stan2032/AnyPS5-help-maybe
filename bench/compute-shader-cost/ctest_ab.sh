#!/bin/bash
# ctest_ab.sh LABEL_A LABEL_B [CTEST_REGEX]
# Runs the same ctest selection twice with the Khronos validation layer, once per label's libSceAgcDriver.prx.
# The test binaries are the ones in $BUILD; only the library differs, so differences come from the recompiler or driver.
set -uo pipefail
source "$(dirname "$0")/common.sh"
a="${1:?usage: ctest_ab.sh LABEL_A LABEL_B [REGEX]}"; b="${2:?}"
regex="${3:-bda|store|_write|flat|global|runtime_format|runtime_buffer|shader_memory|atomic|buffer_load|unaligned|straddle|masked}"
exclude="^guest_|^nkwebkit|^ngs2|^audio|^savedata|^file_writer|^symlink|^libc_|^jsc_|^np_|annotate_module|debt_split|trace_digest|unwrap_self|check_compile|^call_registry|^register_context|^nid_|^gnm_|^agcvsh_"
for label in "$a" "$b"; do
    (cd "$BUILD" && LD_LIBRARY_PATH="$WORK/$label" ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation \
        ctest -R "$regex" -E "$exclude" -j"${JOBS:-3}" --timeout 900 --output-junit "$WORK/results/ctest_$label.xml" > "$WORK/results/ctest_$label.log" 2>&1)
    python3 - "$WORK/results/ctest_$label.xml" "$label" <<'EOF'
import re, sys, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
failed, vuids, total = [], 0, 0
for case in root.iter('testcase'):
    total += 1
    text = ''.join((e.text or '') for e in case.iter() if e.tag in ('system-out', 'failure'))
    vuids += len(re.findall('VUID-', text))
    if case.get('status') not in (None, 'run') or any(e.tag == 'failure' for e in case.iter()):
        failed.append(case.get('name'))
print(f"{sys.argv[2]}: {total} tests, {len(failed)} not passed {sorted(failed)}, VUID mentions {vuids}")
EOF
done
