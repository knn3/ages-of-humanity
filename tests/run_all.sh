#!/usr/bin/env bash
# Runs the regression set in parallel (JOBS at a time, default 6) and prints a one-line result per script.
# Optional: export CHROME=/path/to/chrome (otherwise Playwright's own Chromium is used).
cd "$(dirname "$0")"
TESTS="sv01 sv02 sv03 sv05 sv06 sv07 we01 we02 we03 we04 asc01 asc02 asc03 gdn01 gdn02 sil01 sil02 sim01 sim02 sim03 sim04 spe01 spe02 ngt01 ngt02 geo01 geo02 fc01 fc02 imm01 imm02 occ01 occ02 occ03 occ04 occ05 occ06 tbend chronbold endworld end06 end07 agi01 agi02 agi03 agi04 agi05 agi06 orbittip bodies fslog galaxy galpan moon kepler landmark history closeupfs fshint minimap run2 saves rules futev futpanel epi fates ages orbit system spaceplace spaceres spaceev tbui clicktip3 picks labinfo hover4 hover5 perf_fuzz nar01"
mkdir -p out
# at most JOBS scripts at once (default 6): starting every browser together times out page loads
export JOBS=${JOBS:-6}
printf "%s\n" $TESTS | xargs -P "$JOBS" -I{} sh -c 'python3 "{}.py" > "out/{}.txt" 2>&1; echo "exit $?" >> "out/{}.txt"'
for t in $TESTS; do echo "$t: $(tail -1 out/$t.txt) | PASS lines: $(grep -c PASS out/$t.txt) | page errors: $(grep -c 'PAGEERR\|Traceback' out/$t.txt)"; done
