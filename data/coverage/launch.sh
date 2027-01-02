#!/bin/bash
# compiler launcher: recompiler sources (not their tests) get line coverage, everything else goes through ccache unchanged
for a in "$@"; do case "$a" in */core/shader/recompiler/tests/*) ;; */core/shader/recompiler/*.cpp) exec "$@" -O1 --coverage -fprofile-update=prefer-atomic;; esac; done
exec ccache "$@"
