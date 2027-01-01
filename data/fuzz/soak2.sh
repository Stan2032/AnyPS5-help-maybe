S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; B=$S/wmain/build/tests/agc_driver_fuzz_runner_tests; I=$S/mesa/lvp32l.json
for i in $(seq 300 311); do W=$((i % 2 ? 32 : 64)); WAVE=$W nice -n 15 python3 f2fuzz.py $B $i 120 sf$W $I 45 0; WAVE=$W nice -n 15 python3 wfuzz.py $B 7$i 120 sw$W $I 50; done; echo "soak2 done"
