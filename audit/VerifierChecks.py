"""Exercise the report checker with missing outputs and a mislabelled expression in temporary copies."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile


def run(repo, tool, path):
    return subprocess.run([sys.executable, "-B", str(repo / "tools" / tool), str(path)],
                          text=True, capture_output=True)


def main():
    repo = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as directory:
        out = Path(directory)
        empty = run(repo, "compare_expected.py", out)
        print("Empty results:", empty.returncode, empty.stdout.splitlines()[-1])
        with (out / "search_full.csv").open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow("property seed freq fps part r_updown start_updown r_leftright start_leftright".split())
            writer.writerows([["x-rotation",1,12,23.976,0,.976,36,.1,0],
                              ["y-rotation",2,13,23.976,0,.1,0,-.912,36],
                              ["scale",197,5,25,0,.545,555,.545,555]])
        incomplete = run(repo, "compare_expected.py", out)
        print("Three candidate rows with an unrelated |r| of .545:", incomplete.returncode,
              incomplete.stdout.splitlines()[-1])
        lines = (repo / "aftereffects/wiggle_dump.txt").read_text().splitlines()
        index = next(i for i, line in enumerate(lines) if "\ts_f12\t" in line)
        fields = lines[index].split("\t")
        print("Changed one declared layer index from", fields[3], "to 17 in a disposable dump")
        fields[3] = "17"
        lines[index] = "\t".join(fields)
        dump = out / "perturbed.txt"
        dump.write_text("\n".join(lines) + "\n")
        changed = run(repo, "check_after_effects.py", dump)
        print("Altered dump returned", changed.returncode)
        for line in changed.stdout.splitlines():
            if "FOUND BY SCAN" in line or "lines match," in line:
                print(line)
        lines = (repo / "aftereffects/wiggle_dump.txt").read_text().splitlines()
        altered = 0
        for i, line in enumerate(lines):
            row = line.split("\t")
            if len(row) <= 10 or row[4] != "s_3d" or not row[6].endswith("/ADBE Position"):
                continue
            for k in range(10, len(row)):
                dimensions = row[k].split(",")
                dimensions[2] = row[9].split(",")[2]
                row[k] = ",".join(dimensions)
                altered += 1
            lines[i] = "\t".join(row)
        frozen = out / "frozen_z.txt"
        frozen.write_text("\n".join(lines) + "\n")
        changed = run(repo, "check_after_effects.py", frozen)
        sys.path.insert(0, str(Path(__file__).resolve().parent / "generator"))
        from CheckGenerator import dump_result
        strict = dump_result(frozen, False)
        print("Frozen 3D Z observations:", altered, "public checker exit", changed.returncode,
              "strict checker good rows", strict["rows_within_0.000002"], "of", strict["rows"])


if __name__ == "__main__":
    main()
