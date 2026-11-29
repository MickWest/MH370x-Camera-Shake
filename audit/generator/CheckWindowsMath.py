"""Statically check the January 2014 Windows expression library extracted by WindowsMember.py.
Reads a known hash. Does not load the DLL. Needs llvm-objdump (Xcode on macOS).
"""
from pathlib import Path
import hashlib
import json
import shutil
import struct
import subprocess
import sys


def inspect(path):
    data = path.read_bytes()
    checksum = hashlib.sha256(data).hexdigest()
    if checksum != "ac77e0ba4f12a0f681d466d17864403b60fe2339e1c3d64b32ecb23dc8ff090b":
        raise ValueError("Addresses below describe the documented BEE.dll only.")
    lookup = ["xcrun","llvm-objdump"] if shutil.which("xcrun") else ["llvm-objdump"]
    def disasm(low, high):
        args = lookup+["-d","--no-show-raw-insn",f"--start-address={low:#x}",f"--stop-address={high:#x}",str(path)]
        return subprocess.check_output(args,text=True)
    def at_address(lines, address, required):
        return any(line.strip().startswith(f"{address:x}:") and required in line for line in lines.splitlines())
    init = disasm(0x4dd390,0x4dd658)
    noise = disasm(0x4dd660,0x4ddb10)
    wiggle = disasm(0x4ee9a0,0x4ef0a9)
    sec_info = subprocess.check_output(lookup+["-h",str(path)],text=True)
    assert "coff-x86-64" in sec_info
    # Known image sections: .data starts at 0xbfc000 (raw 0x7fa400),
    # .rdata at 0x89f000 (raw 0x49de00). Assert all expected caller references.
    seed = struct.unpack_from("<I",data,0xc02300-0xbfc000+0x7fa400)[0]
    def double(va):
        return struct.unpack_from("<d",data,va-0x89f000+0x49de00)[0]
    numeric = {
        "applicative_hash":checksum,
        "unsigned_gradient_conversions_all_3":all(at_address(init,a,"cvtsi2sd\t%rax") for a in (0x4dd413,0x4dd430,0x4dd44a)),
        "low_bit_masks":all(at_address(init,a,"$0x1fff") for a in (0x4dd3fd,0x4dd41a,0x4dd43b)),
        "component_offset":all(at_address(init,a,"$0xfffff000") for a in (0x4dd402,0x4dd41f,0x4dd440)),
        "references_seed":at_address(init,0x4dd3aa,"0xc02300"),
        "references_component_scale":at_address(init,0x4dd3b5,"0x8c3258"),
        "output_multiplier_loaded":at_address(noise,0x4dd6d1,"0x8a7418"),
        "output_multiplier_applied":at_address(noise,0x4ddae1,"mulsd\t%xmm8, %xmm14"),
        "initialization_call":at_address(noise,0x4dd683,"0x4dd390"),
        "wiggle_calls_layer_index":at_address(wiggle,0x4eecd9,"0x51d210"),
        "wiggle_calls_noise":at_address(wiggle,0x4eeefe,"0x4dd660")}
    pairs = [(0x4eedf5,0x8c4c88),(0x4eedec,0x8c4c90),(0x4eee3d,0x8a8180),
             (0x4eee5b,0x8a8178),(0x4eee45,0x8a8170),(0x4eee68,0x8a8160),(0x4eee90,0x8a8168)]
    assert all(at_address(wiggle,ins,hex(loc)) for ins,loc in pairs)
    assert all(value for value in numeric.values())
    numeric.update(table_seed=hex(seed),component_scale=double(0x8c3258),output_scale=double(0x8a7418),
                   seven_expression_constants=[double(loc) for ins,loc in pairs])
    return numeric


if __name__=="__main__":
    print(json.dumps(inspect(Path(sys.argv[1])),indent=2))
