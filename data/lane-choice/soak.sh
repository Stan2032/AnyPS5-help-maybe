#!/bin/bash
# many random choice shaders with the strict build; any "wrong" or "fault" is a failure
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; B=$S/wmain/build/tests/agc_driver_fuzz_tables_tests; I=$S/mesa/lvp32l.json; O=$S/lc/soak; mkdir -p $O
SH='"shapes":["uu","uuu","ifuu","ifuuz","uz","zu","d0","u4","br","scs","sc64","rl","rfl1","hzf","hzl","hzm","ifg","ifgz"]'
one(){ timeout 600 python3 pick2.py $B $I $1 $2 3 "{\"junk\":\"$3\",\"wrap\":\"$4\",\"count\":$5,$SH}" -m -j $O/$1.$2.$3.$4.$5.json > $O/$1.$2.$3.$4.$5.txt 2>&1 || echo "FAILED $*"; }
export -f one; export S B I O SH
for s in 21 22 23 24; do for w in 32 64; do echo "$w $s none none 1"; echo "$w $s alu if 2"; echo "$w $s load loop 1"; done; done | xargs -P 3 -L 1 bash -c 'one "$0" "$1" "$2" "$3" "$4"'
python3 - <<'PY'
import glob,json,collections
c=collections.Counter(); k=collections.defaultdict(collections.Counter); bad=[]
for f in glob.glob('/tmp/claude-0/s/148478877255/scratchpad/lc/soak/*.json'):
    for src,sh,x,_ in json.load(open(f)):
        c[x[0]]+=1; k[src][x[0]]+=1
        if x[0] not in ('ok','refused'): bad.append((f.split('/')[-1],src,sh,x[1][:200]))
print('total',dict(c)); print({s:dict(v) for s,v in k.items()}); print('bad',len(bad)); [print(b) for b in bad[:6]]
PY
echo "SOAK DONE $(date -u +%H:%M)"
