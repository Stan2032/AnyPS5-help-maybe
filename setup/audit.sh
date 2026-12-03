#!/usr/bin/env bash
# Re-check every claim behind the fork branches and posted comments on one built tree.
# Usage: setup/audit.sh <anyps5 worktree with build/> <label>
# Needs: lavapipe ICDs in $ICDS (25.2.8, 26.2.6, Mesa main), the validation layer, and the captures
# in /home/user/captures (not in git: they are game code).
set -u
W=${1:?worktree}; LABEL=${2:?label}
S=${SCRATCH:-/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad}
ICDS=${ICDS:-"/usr/share/vulkan/icd.d/lvp_icd.json $S/lvp2626_icd.json $S/lvp_main_icd.json"}
L=${VVL:-/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d}
C=/home/user/captures
R=$W/build/core/libs/prx/libSceAgcDriver/agc_shader_replay
cd "$W" || exit 1
echo "== audit $LABEL at $(git log --oneline -1) $(date -u +%FT%TZ)"
if ninja -C build -n core/libs/prx/libSceAgcDriver/agc_shader_replay tests/agc_driver_d16_depth_copy_tests 2>&1 | grep -qE "Building|Linking|error"; then
  echo "STALE BUILD: build the replay tool and the d16 test for this checkout first"; exit 1
fi
for req in shader_217207ec00_failed.req shader_e001c80100.prepare.req; do
  [ -f "$C/$req" ] || { echo "$req: missing"; continue; }
  a=$(timeout 900 "$R" "$C/$req" 2>&1 | grep -E "^  (recompiled:|resource analysis failed|recompile failed)" | head -1 | cut -c1-110)
  p=$(timeout 900 "$R" --prepare "$C/$req" 2>&1 | grep -E "^  (prepared:|resource analysis failed|prepare failed|.* failed:)" | head -1 | cut -c1-110)
  echo "$req | analysis/recompile: $a | prepare: $p"
done
for icd in $ICDS; do
  log=$(mktemp)
  VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_ICD_FILENAMES=$icd \
    ctest --test-dir build -R '^agc_driver_(d16_depth_copy|waterfall_images)$' -V > "$log" 2>&1
  echo "$(basename "$icd"): $(grep -oE 'Test +#[0-9]+: agc_driver_[a-z0-9_]+ \.+\** *(Passed|Failed|Skipped)' "$log" | sed -E 's/Test +#[0-9]+: //; s/ \.+\** */=/' | tr '\n' ' ') layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' "$log") VUID=$(grep -c 'VUID-' "$log")"
  rm -f "$log"
done
python3 tools/check_conventions.py 2>&1 | tail -1
