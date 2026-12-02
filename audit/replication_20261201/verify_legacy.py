"""Verify the independent reconstruction against Adobe's original noise bytes.

Mach-O loading/call convention adapted from upstream audit/LegacyNoiseCheck.py;
all compared reference values come from our independent legacy_wiggle module.
Only the noise function executes, never an Adobe application or installer.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import struct
import subprocess
import sys
import numpy as np
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE
from unicorn.x86_const import UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RSP, UC_X86_REG_RIP
from legacy_wiggle import noise3, wiggle

LIBRARY_HASH = "994fe3efc304511d348f041a97cb8a8c27fadf7a9563887dfb2a73c0ffe768e0"
DMG_HASH = "76c48c74860f853c3400c272f7beb7187ed6b6e92d53ea5ee45cb670d6b69ef9"
WORK, STOP = 0x1000000, 0x1100000


def fingerprint(path):
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return {"name": path.name, "bytes": path.stat().st_size, "sha256": digest}


def machine(data):
    """Map original Mach-O segments with a scratch stack and return sentinel."""
    guest = Uc(UC_ARCH_X86, UC_MODE_64)
    cursor = 32
    for _ in range(struct.unpack_from("<I", data, 16)[0]):
        kind, size = struct.unpack_from("<II", data, cursor)
        if kind == 0x19:
            name, address, extent, offset, used = struct.unpack_from("<16sQQQQ", data, cursor+8)
            if name.rstrip(b"\0") in (b"__TEXT", b"__DATA"):
                access = UC_PROT_EXEC if name.startswith(b"__TEXT") else UC_PROT_WRITE
                guest.mem_map(address, extent, UC_PROT_READ | access)
                guest.mem_write(address, data[offset:offset+used])
        cursor += size
    guest.mem_map(WORK, 0x10000, UC_PROT_READ | UC_PROT_WRITE)
    guest.mem_map(STOP, 0x1000, UC_PROT_EXEC)
    return guest


def execute(guest, points):
    values = []
    for point in points:
        stack = WORK + 0xfff8
        guest.mem_write(stack, struct.pack("<Q", STOP))
        guest.mem_write(WORK, struct.pack("<3d", *point))
        guest.mem_write(WORK+32, struct.pack("<d", float("nan")))
        for reg, value in ((UC_X86_REG_RSP, stack), (UC_X86_REG_RDI, WORK),
                           (UC_X86_REG_RSI, WORK+32)):
            guest.reg_write(reg, value)
        guest.emu_start(0xcf0b0, STOP, count=1_000_000)
        if guest.reg_read(UC_X86_REG_RIP) != STOP:
            raise RuntimeError("original routine exceeded instruction limit")
        values.append(struct.unpack("<d", guest.mem_read(WORK+32, 8))[0])
    return np.asarray(values)


def static_evidence(data):
    constants = [struct.unpack_from("<d", data, address)[0]
                 for address in range(0x374008, 0x374040, 8)]
    if constants != [0.5123, 0.3373, 7.3923, 2.5271, 0.17312, 0.47512, 0.761234]:
        raise AssertionError("wrapper constants differ")
    decoder = Cs(CS_ARCH_X86, CS_MODE_64)
    sites = {}
    # Short diagnostic fragments, not a disassembly listing.
    for address in (0xcf123, 0xcf161, 0xcf178, 0xebe80, 0xebea3, 0xebf0c, 0xebf86):
        instruction = next(decoder.disasm(data[address:address+15], address, count=1))
        sites[hex(address)] = instruction.mnemonic + " " + instruction.op_str
    return {"wrapper_constants_in_address_order": constants,
            "seven_short_instruction_checks": sites,
            "state_seed": hex(struct.unpack_from("<I", data, 0x563840)[0]),
            "noise_final_multiplier": struct.unpack_from("<d", data, 0x36dec8)[0],
            "whole_wrapper_executed": False,
            "property_and_seed_mapping": "implemented from documented static reading; not executed here",
            "time_quantization": "exact times used; 2014 layer time-scale rounding unverified"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("--dmg", type=Path)
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "results/legacy_verification.json")
    args = parser.parse_args()
    identity = fingerprint(args.library)
    if identity["sha256"] != LIBRARY_HASH:
        parser.error("library differs from documented Adobe CC12.2.1")
    data = args.library.read_bytes()
    guest = machine(data)
    # This seed is fixed before execution and differs from the upstream harness.
    points = np.random.default_rng(20261201).uniform(-16000, 16000, (4096, 3))
    actual = execute(guest, points)
    predicted = noise3(*points.T)
    wrong_version = noise3(*points.T, version="2026")
    random_error = float(np.max(np.abs(actual-predicted)))
    paths = []
    for rate in (24.0, 24000/1001):
        times = np.arange(36, 276) / rate
        for frequency, prop, seed in ((12, 10, 1), (13, 11, 2)):
            a, b = prop/7.3923+.17312, seed*.3373+.47512
            c = frequency*(times+.761234)+seed*.5123
            path = np.column_stack((c, np.full(240, b), np.full(240, a)))
            result = execute(guest, path)
            error = float(np.max(np.abs(result-wiggle(times, frequency, prop, seed))))
            paths.append({"fps": rate, "frequency": frequency, "property": prop,
                          "seed": seed, "points": 240, "max_abs_error": error})
    check = {"random_points": 4096, "random_seed": 20261201,
             "random_max_abs_error": random_error,
             "wrong_version_control_rms": float(np.sqrt(np.mean((actual-wrong_version)**2))),
             "wrapper_noise_path_checks": paths,
             "tolerance_fixed_before_run": 1e-12}
    passed = max([random_error] + [row["max_abs_error"] for row in paths]) < 1e-12
    passed &= check["wrong_version_control_rms"] > 0.1
    repo = Path(__file__).resolve().parents[2]
    report = {"generated_utc": datetime.now(timezone.utc).isoformat(), "passed": bool(passed),
              "source_revision": "7e7a84c13b35f161fbfe6f0741e11f275c4afd71",
              "checkout_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip(),
              "environment": {"os": platform.platform(), "machine": platform.machine(),
                              "python": platform.python_version(),
                              "packages": {name: importlib.metadata.version(name) for name in ("numpy", "unicorn", "capstone")}},
              "implementation": fingerprint(Path(__file__).with_name("legacy_wiggle.py")),
              "verifier": fingerprint(Path(__file__)), "library": identity,
              "original_binary_comparison": check, "static_reading": static_evidence(data),
              "independence": "new numerical implementation; original-routine harness mechanics adapted from upstream audit; not blind to claimed settings; EXPECTED.md not read",
              "source_url": "https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg"}
    if args.dmg:
        report["fresh_official_download"] = fingerprint(args.dmg)
        if report["fresh_official_download"]["sha256"] != DMG_HASH:
            raise AssertionError("download hash differs")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": bool(passed), **check}, indent=2))
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
