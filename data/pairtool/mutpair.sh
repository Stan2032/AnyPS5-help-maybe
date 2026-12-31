#!/bin/bash
# undo each fix; its test must fail
S=/tmp/claude-0/s/148478877255/scratchpad; R=$S/mutpair; mkdir -p $R
m(){ d=$R/$1; mkdir -p $d; cp -r /home/user/tool-pair/tools $d/; cp /home/user/tool-pair/docs -r $d/ 2>/dev/null; python3 - "$d/tools/performance_pair.py" "$2" "$3" <<'PY'
import sys
p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(s.count(a),a); open(p,'w').write(s.replace(a,b))
PY
(cd $d; timeout 100 python3 tools/tests/test_performance_pair.py $4 > log 2>&1; echo "$1 rc=$? $(grep -E '^(FAIL|ERROR):' log | cut -c1-110 | tr '\n' ';') $(tail -1 log)"); }
m untracked '"status", "--porcelain")' '"status", "--porcelain", "--untracked-files=no")' Commits &
m options 'options.read_text(encoding="utf-8") == wanted' 'True' Build &
m cache '    title_run.require_shader_caches({**os.environ, **entry.get("env", {})})' '    pass' Preflight &
m saves '        title_run.check_files(entry["files"])' '        pass' Preflight &
wait
