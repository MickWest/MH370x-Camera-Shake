"""Check the 2014 numerical noise routine against the reconstruction using an x86 CPU emulator.

Requires NumPy, Unicorn 2 and the owner's documented CC 12.2.1 Mac BEE.dylib.
The library is read into guest memory. No application or installer is launched.
Run on Linux: python -B audit/LegacyNoiseCheck.py /path/to/BEE.dylib
"""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import struct
import sys

import numpy as np
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE
from unicorn.x86_const import UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RSP, UC_X86_REG_RIP


DIGEST = "994fe3efc304511d348f041a97cb8a8c27fadf7a9563887dfb2a73c0ffe768e0"
NOISE_FUNCTION = 0xcf0b0
WORK = 0x1000000
RETURN = 0x1100000


def prepare(library):
    guest = Uc(UC_ARCH_X86, UC_MODE_64)
    commands = struct.unpack_from("<I", library, 16)[0]
    cursor = 32
    for _ in range(commands):
        cmd, size = struct.unpack_from("<II", library, cursor)
        if cmd == 0x19:  # LC_SEGMENT_64; no loader or external functions are needed
            name, va, length, offset, count = struct.unpack_from("<16sQQQQ", library, cursor + 8)
            section = name.rstrip(b"\0")
            if section in (b"__TEXT", b"__DATA"):
                perm = UC_PROT_READ | (UC_PROT_EXEC if section == b"__TEXT" else UC_PROT_WRITE)
                guest.mem_map(va, length, perm)
                guest.mem_write(va, library[offset:offset+count])
        cursor += size
    guest.mem_map(WORK, 0x10000, UC_PROT_READ | UC_PROT_WRITE)
    guest.mem_map(RETURN, 0x1000, UC_PROT_EXEC)
    return guest


def sample(guest, point):
    stack = WORK + 0xfff8
    guest.mem_write(stack, struct.pack("<Q", RETURN))
    guest.mem_write(WORK, struct.pack("<3d", *point))
    guest.mem_write(WORK + 32, struct.pack("<d", float("nan")))
    guest.reg_write(UC_X86_REG_RSP, stack)
    guest.reg_write(UC_X86_REG_RDI, WORK)
    guest.reg_write(UC_X86_REG_RSI, WORK + 32)
    guest.emu_start(NOISE_FUNCTION, RETURN, count=1_000_000)
    if guest.reg_read(UC_X86_REG_RIP) != RETURN:
        raise RuntimeError("The numerical routine did not return within the instruction limit")
    return struct.unpack("<d", guest.mem_read(WORK + 32, 8))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        parser.error("Use Linux for this check. The native macOS arm64 Unicorn 2.1.4 engine crashed during initialization on the audit machine.")
    binary = args.library.read_bytes()
    if hashlib.sha256(binary).hexdigest() != DIGEST:
        parser.error("Input differs from the documented CC 12.2.1 library")
    sys.path.insert(0, str(args.repo / "tools"))
    from ae_wiggle import noise3, wiggle

    guest = prepare(binary)
    random_points = np.random.default_rng(370).uniform(-16000, 16000, (4096, 3))
    original = np.array([sample(guest, p) for p in random_points])
    reference = noise3(*random_points.T, version="2014")
    modern = noise3(*random_points.T, version="2026")
    results = {"source_sha256": DIGEST, "random_points": len(original),
               "max_abs_error_2014": float(np.max(abs(original - reference))),
               "rms_error_modern_control": float(np.mean((original - modern)**2)**0.5)}
    t = (np.arange(240) + 36) * 1001 / 24000
    predictions = []
    for freq, seed, prop in [(12, 1, 10), (13, 2, 11)]:
        px = freq * (t + 0.761234) + seed * 0.5123
        points = [(x, seed * 0.3373 + 0.47512, prop / 7.3923 + 0.17312) for x in px]
        values = np.array([sample(guest, p) for p in points])
        predictions.append(values)
        results[f"max_abs_error_{freq}Hz"] = float(max(abs(values - wiggle(t, freq, prop=prop, seed=seed))))
    k = np.arange(240) / 240
    design = np.column_stack([*predictions, np.ones(240), k, k*k])
    tracks = np.genfromtxt(args.repo / "data/measured_shake.csv", delimiter=",", names=True)
    for axis in ("wing_y", "nose_x"):
        y = tracks[axis]
        gains = np.linalg.lstsq(design, y, rcond=None)[0]
        results[axis + "_r"] = float(np.corrcoef(y - design[:, 2:] @ gains[2:],
                                                  design[:, :2] @ gains[:2])[0, 1])
    print(json.dumps(results, indent=2))
    if max(results[key] for key in results if key.startswith("max_abs_error")) > 1e-10:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
