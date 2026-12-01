"""Run the exact upstream quick commands on Windows without requiring Bash.

This is a reproduction of upstream code, separate from the independently
written replication. It keeps the log filenames read by compare_expected.py.
Provide real ffmpeg and ffprobe executables on PATH.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STEPS = [
    ("step1_selftest", ["tools/ae_wiggle.py", "--selftest"]),
    ("step1_after_effects", ["tools/check_after_effects.py"]),
    ("step1_adobe_notice", ["tools/check_adobe_notice.py"]),
    ("step2_measure", ["tools/measure_shake.py", "--out", "out/measured_shake.csv"]),
    ("step3_fit", ["tools/fit_wiggle.py", "--out", "out/fit.json"]),
    ("step3_whole_clip", ["tools/whole_clip.py", "--out", "out/whole_clip.csv"]),
    ("step3_information", ["tools/information.py", "--out", "out/information.json"]),
    ("step4_search", ["tools/search_wiggle.py", "--out", "out/search.csv"]),
    ("step4_holdout", ["tools/search_wiggle.py", "--frames", "0-119", "--out", "out/search_half.csv"]),
    ("step4_plant", ["tools/search_wiggle.py", "--plant", "--seeds", "1-40", "--out", "out/search_plant.csv"]),
    ("step4_seed0", ["tools/search_wiggle.py", "--seeds", "0-0", "--props", "all", "--out", "out/search_seed0.csv"]),
    ("step4_other_video_check", ["tools/test_other_video.py", "--drone"]),
]


def main():
    os.chdir(ROOT)
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    (ROOT / "out").mkdir(exist_ok=True)
    records = []
    for name, args in STEPS:
        print(f"Running upstream {name}", flush=True)
        completed = subprocess.run([sys.executable, *args], stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        log = ROOT / "out" / (name + ".txt")
        log.write_text(completed.stdout, encoding="utf-8")
        records.append(dict(command=["python", *args], exit_code=completed.returncode,
                            log=log.relative_to(ROOT).as_posix(),
                            log_sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
        print(f"  exit {completed.returncode}; full output in {log.relative_to(ROOT)}", flush=True)
        if completed.returncode:
            print(completed.stdout)
            raise SystemExit(completed.returncode)
    comparison = subprocess.run([sys.executable, "tools/compare_expected.py", "out/"],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding="utf-8", errors="replace")
    (HERE / "results/upstream_comparison.txt").write_text(comparison.stdout, encoding="utf-8")
    records.append(dict(command=["python", "tools/compare_expected.py", "out/"], exit_code=comparison.returncode))
    (HERE / "results/upstream_commands.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    print(comparison.stdout)
    raise SystemExit(comparison.returncode)


if __name__ == "__main__":
    main()
