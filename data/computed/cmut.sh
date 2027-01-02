#!/bin/bash
# remove one safeguard at a time, rebuild the driver, run the test
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; F=core/shader/recompiler/Optimization/src/ResourceTracker.cpp
mut(){ git -C $W checkout -q -- $F; python3 - "$W/$F" "$2" "$3" <<'PY' || { echo "$1 NOT APPLIED"; return; }
import sys
p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,s.count(a); open(p,'w').write(s.replace(a,b))
PY
nice -n 3 ninja -C $W/build -j4 core/libs/libs/unpatched/libSceAgcDriver.prx > $S/wl/cm.log 2>&1 || { echo "$1 BUILD FAILED"; return; }
bash $S/wv/t.sh $W $S/mesa/lvp26.2.6.json cmut_$1 '^(agc_driver_descriptor_web_faults)$' > /dev/null 2>&1; echo "$1: $(grep -aE '^[0-9]+: ' $S/wv/cmut_$1.log | grep -aE 'descriptor web fault|AGC graphics|EXCEPTION|terminate' | tail -1 | cut -c1-210) [$(grep -aoE '(Passed|Failed|SegFault|Timeout|Subprocess aborted)' $S/wv/cmut_$1.log | head -1)]"; }
mut origin "        m_readOrigins.emplace(flat, read.Parent());
" ""
mut partial "if (first == nullptr || read == nullptr || !FollowsBufferRead(*first, *read, dword)) {" "if (false) {"
mut checked "if (!checked && SplitDescriptorEdges" "if (SplitDescriptorEdges"
mut fallback "if (selector == nullptr && split[0] && HoldsFlatBufferRead(*handles[0])) {" "if (false) {"
mut whole "if (!std::ranges::all_of(dwords, [&](const auto& words) { return std::ranges::any_of(words, follows); })) {" "if (false) {"
mut guards "            reads.push_back({copy, slot});
            m_guardedSlots.reset();
" "            reads.push_back({copy, slot});
"
mut offset " && EquivalentValue(resources, read.Argument(1), first.Argument(1))" ""
mut dropped "                        m_droppedValues = true;
" ""
mut copyorigin "            m_readOrigins.emplace(copy, origin->second);
        }
" "        }
"
mut samplerorigin "                m_readOrigins.emplace(copy, block);
" ""
git -C $W checkout -q -- $F; nice -n 3 ninja -C $W/build -j4 core/libs/libs/unpatched/libSceAgcDriver.prx > $S/wl/cm.log 2>&1; echo "CMUT DONE $(date -u +%H:%M)"
