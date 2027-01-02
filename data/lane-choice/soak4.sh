#!/bin/bash
# random per-lane choices at 32 lanes: the fix and main + 34602 on the same programs (new seeds)
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; export S B=$S/lc/p4_bin/agc_driver_fuzz_tables_tests I=$S/mesa/lvp32l.json O=$S/lc/soak4
export SH='"shapes":["uu","uuu","ifuu","ifuuz","vu","vv","ifvu","kk","uz","zu","d0","u4","br","scs","sc64","rl","rfl1","hzf","hzl","hzm","ifg","ifgz"]'
one(){ LD_LIBRARY_PATH=$S/lc/$1 nice -n 10 timeout 900 python3 pick2.py $B $I $2 $3 3 "{\"junk\":\"$4\",\"wrap\":\"$5\",\"count\":$6,$SH}" -m -j $O/$1.$2.$3.$4.$5.$6.json > $O/$1.$2.$3.$4.$5.$6.txt 2>&1 || echo "FAILED $*"; }
export -f one
for s in 41 42 43 44; do for w in 32 64; do for v in p4_fix p4_base; do echo "$v $w $s none none 1"; echo "$v $w $s alu if 2"; echo "$v $w $s load loop 1"; done; done; done | xargs -P 2 -L 1 bash -c 'one "$0" "$1" "$2" "$3" "$4" "$5"'
python3 - <<'PY'
import glob,json,collections
for v in ('p4_fix','p4_base'):
    c=collections.Counter(); k=collections.defaultdict(collections.Counter); bad=[]
    for f in sorted(glob.glob(f'/tmp/claude-0/s/148478877255/scratchpad/lc/soak4/{v}.*.json')):
        for src,sh,x,_ in json.load(open(f)):
            c[x[0]]+=1; k[src][x[0]]+=1
            if x[0] not in ('ok','refused'): bad.append((f.split('/')[-1],src,x[0],str(x[1])[:160]))
    print(v,'total',sum(c.values()),dict(c)); print('  ',{s:dict(n) for s,n in sorted(k.items())}); print('   bad',len(bad)); [print('   ',b) for b in bad[:6]]
PY
echo "SOAK4 DONE $(date -u +%H:%M)"
