#!/bin/bash
# break the fix in one way at a time; every mutation must make a test fail. none = the fix itself (must pass)
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wmain; F=core/shader/recompiler/Optimization/src/ResourceTracker.cpp; O=$S/lc/mut; mkdir -p $O
for m in none no_numbered_lane fold_instead_of_refuse images_only mixed_halves_allowed takes_over_main; do
  cp $S/lc/ResourceTracker.strict.cpp $F; python3 - $m $F <<'PY'
import sys
m,p=sys.argv[1:]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(m,s.count(a)); s=s.replace(a,b)
if m=='no_numbered_lane': rep('return value.Opcode() == IrOpcode::ReadFirstLane || (laneChoice && LaneRead(value));','return value.Opcode() == IrOpcode::ReadFirstLane || (laneChoice && false && LaneRead(value));')
if m=='fold_instead_of_refuse': rep('if (web.laneChoice || StrictDescriptorWebs()) {','if (StrictDescriptorWebs()) {',2)
if m=='images_only': rep('if (!split[slot] && RefusedLaneChoice(inst, *handles[slot])) {','if (slot == 0u && !split[slot] && RefusedLaneChoice(inst, *handles[slot])) {')
if m=='mixed_halves_allowed': rep('} else if (value->HasImmediate() || LaneInvariantDword(*value) || (select &&','} else if (true || value->HasImmediate() || LaneInvariantDword(*value) || (select &&')
if m=='takes_over_main': rep('return !ValidateSource(descriptor, badDword);','static_cast<void>(ValidateSource(descriptor, badDword)); return true;')
open(p,'w').write(s)
PY
  nice ninja -C build agc_shader_memory_tests agc_driver_waterfall_images_tests agc_driver_descriptor_web_faults_tests > $O/$m.build 2>&1 || { echo "$m BUILD FAILED"; grep -m2 error: $O/$m.build; continue; }
  (timeout 100 build/tests/agc_shader_memory_tests > $O/$m.sm 2>&1; echo $? > $O/$m.smrc) & (timeout 100 bash $S/lc/one.sh '^agc_driver_(descriptor_web_faults|waterfall_images)$' mut_$m "" > $O/$m.gpu 2>&1) & wait
  echo "$m: plan test exit $(cat $O/$m.smrc) $( [ "$(cat $O/$m.smrc)" = 0 ] || tail -1 $O/$m.sm | cut -c1-170)"; head -1 $O/$m.gpu | sed 's/.*agc_driver_descriptor_web_faults/  dwf/; s/;.*agc_driver_waterfall_images/ ; loops/' | cut -c1-150; grep -aE '^[0-9]+: (AGC|ShaderRecompiler|GetImage|a per|Waterfall|.*(not refused|did not|wrong))' $S/lc/one.mut_$m.log | grep -v lane-operations | cut -c1-220 | head -3
done
cp $S/lc/ResourceTracker.strict.cpp $F; nice ninja -C build agc_shader_memory_tests agc_driver_waterfall_images_tests agc_driver_descriptor_web_faults_tests agc_driver_fuzz_tables_tests agc_driver_fuzz_runner_tests > $O/final.build 2>&1; echo "restored, build rc $?"; git diff --stat | tail -1; echo MUT DONE
