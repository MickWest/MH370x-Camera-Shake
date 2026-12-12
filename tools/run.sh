#!/usr/bin/env bash
# Run the steps of README.md and save their output in out/, under the names that tools/compare_expected.py reads.
#   bash tools/run.sh quick | search-full | search-2026 | search-position | long | all | compare | challenge | contrails
# quick: the self-test, the check against After Effects' own values, the check of Adobe's notice, the measurement, the
#        fit, the whole clip, the count of information, a small search, a hold-out search, the hold-out block test, the planted control, the
#        search of seed 0 and the test for other videos on the drone video (about 2 minutes).
# long: the three full searches, one after the other (about 1 hour on one core; less with more cores).
# all: quick, long, then compare. The GitHub workflow runs the same steps.
# challenge: the tests of docs/RESPONSES.md, entry 3, that need only this repository (seconds). Not part of "all" or of
#        the comparison; our numbers for them are in docs/EXPECTED.md.
# contrails: the contrails against the airliner, docs/CONTRAILS.md (about 2 minutes; ends with three PASS lines). Not part
#        of "all" or of the comparison; our numbers for it are in docs/EXPECTED.md.
set -euo pipefail
SELF="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
cd "$(dirname "$SELF")/.."
mkdir -p out
export PYTHONDONTWRITEBYTECODE=1
PY=${PYTHON:-python3}

step() {
    local name=$1
    shift
    echo "== $name: $*"
    "$@" 2>&1 | tee "out/$name.txt"
}

case "${1:-}" in
    quick)
        step step1_selftest "$PY" tools/ae_wiggle.py --selftest
        step step1_after_effects "$PY" tools/check_after_effects.py
        step step1_adobe_notice "$PY" tools/check_adobe_notice.py
        step step2_measure "$PY" tools/measure_shake.py --out out/measured_shake.csv
        step step3_fit "$PY" tools/fit_wiggle.py --out out/fit.json
        step step3_whole_clip "$PY" tools/whole_clip.py --out out/whole_clip.csv
        step step3_information "$PY" tools/information.py --out out/information.json
        step step4_search "$PY" tools/search_wiggle.py --out out/search.csv
        step step4_holdout "$PY" tools/search_wiggle.py --frames 0-119 --out out/search_half.csv
        step step4_holdout_blocks "$PY" tools/holdout_blocks.py
        step step4_plant "$PY" tools/search_wiggle.py --plant --seeds 1-40 --out out/search_plant.csv
        step step4_seed0 "$PY" tools/search_wiggle.py --seeds 0-0 --props all --out out/search_seed0.csv
        step step4_other_video_check "$PY" tools/test_other_video.py --drone
        ;;
    search-full)
        step search-full "$PY" tools/search_wiggle.py --seeds 1-200 --out out/search_full.csv ;;
    search-2026)
        step search-2026 "$PY" tools/search_wiggle.py --seeds 1-200 --version 2026 --out out/search_full_2026.csv ;;
    search-position)
        step search-position "$PY" tools/search_wiggle.py --props position,anchor --seeds 1-300 --out out/search_position.csv ;;
    long)
        for s in search-full search-2026 search-position; do bash "$SELF" "$s"; done ;;
    all)
        bash "$SELF" quick
        bash "$SELF" long
        bash "$SELF" compare
        ;;
    compare)
        "$PY" tools/compare_expected.py out ;;
    challenge)
        step challenge_vibration "$PY" tools/challenge_tests.py vibration
        step challenge_oddeven "$PY" tools/challenge_tests.py oddeven
        step challenge_window "$PY" tools/challenge_tests.py window
        ;;
    contrails)
        step contrails "$PY" tools/contrail_blur.py all
        ;;
    *)
        sed -n '2,12p' "$SELF"
        exit 2
        ;;
esac
