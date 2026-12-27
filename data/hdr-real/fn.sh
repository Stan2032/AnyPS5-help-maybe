one(){ l=$1; q=$2; n=$(basename $q | cut -c1-17); mkdir -p $O/$l/$n; cp $q $O/$l/$n/c.req; cd $O/$l/$n; rm -f *.spv *.spv_; ANYPS5_NO_SHADER_CACHE=1 REPLAY_FREEZE=1 timeout 1500 $O/replay_$l --prepare --spv c.req > frozen.log 2>&1; mv $(ls -t *.spv | head -1) frozen.spv_ 2>/dev/null
  spirv-dis --raw-id frozen.spv_ > f.dis 2>/dev/null || spirv-dis frozen.spv_ > f.dis; echo "$l $n words=$(( $(stat -c%s frozen.spv_)/4 )) $(python3 - f.dis <<'PY'
import re,sys,collections
t=open(sys.argv[1]).read(); names=dict(re.findall(r'OpName (%\w+) "([^"]+)"',t)); c=collections.Counter(names.get(x,x) for x in re.findall(r'OpFunctionCall %\w+ (%\w+)',t))
print('calls:',' '.join(f'{k}={v}' for k,v in c.most_common() if 'bda' in k)[:400])
PY
)"; rm -f f.dis; }
rv(){ ( ulimit -c 0; env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so timeout 600 $S/bench_work/pipeline_cost $O/$1/$2/frozen.spv_ 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ' ); }
