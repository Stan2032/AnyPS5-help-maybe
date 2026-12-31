S=/tmp/claude-0/s/148478877255/scratchpad; cd /home/user/tool-pair
mutate(){ d=$(mktemp -d $S/mut4/$1.XXXX); cp -r tools $d/; python3 - "$d/tools/performance_pair.py" "$2" "$3" <<'EOF' || { echo "$1 PATTERN MISSING"; return; }
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)>=1,a; open(p,'w').write(s.replace(a,b))
EOF
timeout 110 python3 $d/tools/tests/test_performance_pair.py $4 > $d/log 2>&1 && echo "$1 SURVIVED" || echo "$1 caught ($(grep -cE '^(FAIL|ERROR):' $d/log))"; }
F="Preflight Commits Build Arguments Report OrderAndChecks"
mutate scene 'if not args.scene.strip()' 'if False and not args.scene.strip()' "$F" & mutate tty 'if os.name != "nt" and not (sys' 'if False and not (sys' "$F" & mutate absent 'if absent:' 'if False:' "$F" & mutate lacking 'if lacking:' 'if False:' "$F" & wait
mutate package 'if args.title not in found:' 'if False:' "$F" & mutate overlap 'if package == out' 'if False and package == out' "$F" & mutate wind 'if args.trace_seconds and start' 'if False and start' "$F" & mutate nosaves 'if not files:' 'if False:' "$F" & wait
mutate nopull '.returncode == 2:' '.returncode == 99:' "$F" & mutate comp '"CMAKE_CXX_COMPILER"))' '"XX"))' "$F" & mutate force '"--force", ' '' "$F" & mutate mbase 'if done.returncode == 1:' 'if False:' "$F" & wait
mutate same 'if len(commits_seen) == 2' 'if len(commits_seen) == 9' "$F" & mutate config 'if differences:' 'if False:' "$F" & mutate apart 'max(before) < min(after)' 'True' "$F" & mutate chance '200 / math' '100 / math' "$F" & wait
mutate norep 'if repeated:' 'if False:' EndToEnd & mutate retry 'if failures == retries:' 'if True:' EndToEnd & wait
mutate retr0 'if failures == retries:' 'if failures > 5:' EndToEnd.test_failed_capture_is_named_when_no_retry_is_left & mutate mem '("_sd", "_sd_mem")' '("_sd",)' EndToEnd & wait
mutate cfgfirst 'configure + compile_both' 'sorted(configure + compile_both, key=lambda item: item[0])' "$F" & mutate advice 'if side == "main" else ""' 'if False else ""' "$F" & mutate exitcode 'if run.get("exit_code")' 'if False' EndToEnd.test_failed_capture_is_named_when_no_retry_is_left & wait
mutate order 'else SIDES[::-1]' 'else SIDES' "$F" & mutate dirty 'is not False:' 'is True:' "$F" & mutate local 'if git(source, "status"' 'if False and git(source, "status"' "$F" & mutate sparse '== "true":' '== "never":' "$F" & wait
mutate inside 'if games.resolve() in (out, *out.parents)' 'if False' "$F" & wait
echo MUTDONE
