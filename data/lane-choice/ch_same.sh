#!/bin/bash
# Choice with the stricter lane comparison: soak4's programs again, compared one by one with the PR's results, then its tests on 4 renderers
S=/tmp/claude-0/s/148478877255/scratchpad; mkdir -p $S/lc/ch_same; cp $S/wv/ch_same/* $S/lc/ch_same/
sed -e 's/for v in p4_fix p4_base/for v in ch_same/g' -e '/^python3 - /,$d' $S/lc/soak4.sh > $S/lc/soak5.sh 2>/dev/null || sed -e 's/for v in p4_fix p4_base/for v in ch_same/g' -e '/^python3 - /,$d' /home/user/claude-context/data/lane-choice/soak4.sh > $S/lc/soak5.sh
grep -c 'for v in ch_same' $S/lc/soak5.sh; bash $S/lc/soak5.sh
python3 - <<'PY'
import glob,json,collections
d='/tmp/claude-0/s/148478877255/scratchpad/lc/soak4/'; C=collections.Counter(); n=0
for f in sorted(glob.glob(d+'ch_same.*.json')):
    a=json.load(open(f.replace('ch_same.','p4_fix.'))); b=json.load(open(f)); assert len(a)==len(b)
    for x,y in zip(a,b):
        assert x[0]==y[0] and x[1]==y[1],(x[:2],y[:2]); C[(x[2][0],y[2][0])]+=1; n+=1
print('files',len(glob.glob(d+'ch_same.*.json')),'programs',n,'PR result -> stricter result',dict(C))
PY
for r in "26.2.6 $S/mesa/lvp26.2.6.json 2626" "26.0.8 $S/mesa/lvp26.0.8.json 2608" "25.2.8 /usr/share/vulkan/icd.d/lvp_icd.json 2528"; do set -- $r; bash $S/wv/t.sh $S/ts $2 chs_$3 '^(agc_shader_memory|agc_driver_descriptor_web_faults|agc_driver_waterfall_images)$' | tail -2; done
bash $S/wv/t32.sh $S/ts chs_32l '^(agc_driver_descriptor_web_faults|agc_driver_waterfall_images)$' | tail -2; echo "CH SAME DONE $(date -u +%H:%M)"
