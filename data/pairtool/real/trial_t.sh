#!/bin/bash
# trial NAME MAIN CHANGE : the whole tool on two real builds, 4 captures each
S=/tmp/claude-0/s/148478877255/scratchpad; cd /home/user/tool-pair
export XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
exec xvfb-run -a -s "-screen 0 1280x720x24" python3 tools/performance_pair.py PPSA00001 --games $S/real/games --builds $S/pair/$2 $S/pair/$3 --scene "crash and saves" --rounds 2 --saves $S/pair/saves --trace-frames 100:300 --warmup-seconds 3 --seconds 13 --out $S/pair/out_$1
