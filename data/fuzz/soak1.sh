S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; B=$S/wmain/build/tests/agc_driver_fuzz_runner_tests; I=$S/mesa/lvp26.2.6.json
for i in $(seq 100 112); do MODE=bits nice -n 15 python3 fuzz.py $B $i 400 sb $I 50; nice -n 15 python3 fuzz.py $B 9$i 250 sg $I 60; done; echo "soak1 done"
