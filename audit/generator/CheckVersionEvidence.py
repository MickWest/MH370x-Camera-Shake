"""Fingerprint local Adobe binaries and extract only numerical evidence to stdout.

Usage: python3 -B CheckVersionEvidence.py /path/to/12.2.1.dmg /path/to/13.2.dmg
The DMGs are read with 7z and zipfile. Temporary copies auto-expire.
macOS only; the binaries are never loaded or executed. Omit/adjust installed
application names below on a different machine.
"""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re
import struct
import subprocess
import tempfile
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def function_disassembly(path, arch, symbol):
    # otool prints subsequent functions as well. Stop reading after the requested symbol ends.
    args = ["/usr/bin/otool","-arch",arch,"-p",symbol,"-tvV",str(path)]
    with subprocess.Popen(args, stdout=subprocess.PIPE, text=True) as proc:
        lines = []
        found = False
        for line in proc.stdout:
            if line.startswith(symbol+":"):
                found = True
            elif found and re.match(r"^[0-9a-f]{16}\s",line):
                lines.append(line.rstrip())
            elif found:
                break
        proc.stdout.close()
        if not lines:
            raise ValueError("Cannot locate "+symbol)
    return lines


def legacy(dmg, scratch):
    inventory = subprocess.check_output(["7z","l","-ba","-slt",str(dmg)],text=True)
    member = next(line[7:] for line in inventory.splitlines()
                  if line.startswith("Path = ") and re.search(r"/AdobeAfterEffects\d+AllTrial-[^/]+\.zip$",line))
    with tempfile.TemporaryFile() as raw_zip:
        subprocess.run(["7z","x","-so",str(dmg),member],stdout=raw_zip,check=True)
        raw_zip.seek(0)
        with zipfile.ZipFile(raw_zip) as archive:
            name = next(n for n in archive.namelist() if n.endswith("/Frameworks/BEE.dylib"))
            bee = archive.read(name)
            bee_member_date = archive.getinfo(name).date_time
            app = name.split("/Frameworks/")[0]
            plist = plistlib.loads(archive.read(app+"/Info.plist"))
    path = scratch / (dmg.stem+"-BEE.dylib")
    path.write_bytes(bee)
    asm = function_disassembly(path, "x86_64", "__Z11BEEp_Noise3PdS_")
    wig = function_disassembly(path, "x86_64", "__ZN24BEEp_CPropertyDispatcher6wiggleERN8ScScript9ArgumentsE")
    def locations(fragment, lines):
        return [s[:16].lstrip("0") for s in lines if re.search(fragment,s)]
    result = {
        "dmg":dmg.name,"dmg_bytes":dmg.stat().st_size,"dmg_sha256":digest(dmg.read_bytes()),"zip_member":member,
        "bee_member":name,"bee_member_local_timestamp":bee_member_date,"bee_bytes":len(bee),"bee_sha256":digest(bee),"plist_version":plist["CFBundleVersion"],
        "noise_symbol_address":asm[0][:16].lstrip("0"),"gradient_float_conversions":{
            "zero_extended":locations(r"cvtsi2sd\s+%r(?:di|cx|bx),",asm[:120]),
            "signed_32bit":locations(r"cvtsi2sd[l]?\s+%edi,",asm[:120])},
        "wiggle_calls_noise_at":locations(r"callq\s+__Z11BEEp_Noise3", wig),
        "math_switch_at":locations("UseBuggyWiggleMath",asm),
        "debug_db_read_at":locations("DebugDatabase8Instance",asm),
    }
    # These offsets were recovered by following PC-relative references in the
    # specific Intel binaries listed by their SHA above. Each library's base VA
    # is zero and these sections have matching file offsets and VM addresses.
    is13 = plist["CFBundleVersion"].startswith("13.")
    const = 0x382d30 if is13 else 0x374008
    result["seven_expression_constants"] = struct.unpack_from("<7d",bee,const)
    result["table_seed"] = hex(struct.unpack_from("<I",bee,0x591620 if is13 else 0x563840)[0])
    if is13:
        result["default_multiplier"] = struct.unpack_from("<d",bee,0x590f90)[0]
        result["other_multiplier_initializer"] = struct.unpack("<d",struct.pack("<Q",0x4008000000000000))[0]
        result["debug_value_label"] = bee[0x463186:].split(b"\0",1)[0].decode()
    else:
        result["multiplier"] = struct.unpack_from("<d",bee,0x36dec8)[0]
        result["octave_cap_constant_at_0x36d4e8"] = struct.unpack_from("<d",bee,0x36d4e8)[0]
        result["zero_guard_constant_at_0x36d558"] = struct.unpack_from("<d",bee,0x36d558)[0]
    return result


def section_bytes(path, arch, target):
    header = subprocess.check_output(["/usr/bin/otool","-arch",arch,"-l",str(path)],text=True)
    block = next(b for b in header.split("Section\n") if b.startswith("  sectname "+target+"\n"))
    loc = int(re.search(r"\boffset (\d+)",block)[1])
    n = int(re.search(r"\bsize (0x\w+)",block)[1],16)
    data = path.read_bytes()
    if data[:4]==b"\xca\xfe\xba\xbe":
        for i in range(struct.unpack_from(">I",data,4)[0]):
            cpu, _, pos, _, _ = struct.unpack_from(">IIIII",data,8+20*i)
            if cpu==0x0100000c and arch=="arm64":
                loc += pos
                break
        else:
            raise ValueError("missing architecture")
    return data[loc:loc+n]


def installed():
    out = {}
    for path in sorted(Path("/Applications").glob("Adobe*/*.app/Contents/Frameworks/BEE.dylib")):
        if "After Effects" not in str(path) and "Media Encoder" not in str(path) and "Premiere Pro" not in str(path):
            continue
        init = function_disassembly(path,"arm64","__GLOBAL__sub_I_BEE_Eval.cpp")
        noise = function_disassembly(path,"arm64","__Z11BEEp_Noise3PdS_")
        text = section_bytes(path, "arm64", "__text")
        idx = int(noise[0][:16],16)
        blob = path.read_bytes()
        out[path.parts[2]] = {
            "bee_sha256":digest(blob),"arm64_text_sha256":digest(text),"arm64_text_length":len(text),
            "noise3_address":hex(idx),"noise_instructions":len(noise),
            "gradient_signed_conversions":[s[:16].lstrip("0") for s in init if re.search(r"\bscvtf\s+d\d+, w\d+",s)],
            "gradient_unsigned_conversions":[s[:16].lstrip("0") for s in init if re.search(r"\bucvtf\s+d\d+, w\d+",s)],
            "named_switch_in_dylib":b"UseBuggyWiggleMath" in blob,
        }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("installers",type=Path,nargs=2)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        result = {"installers":[legacy(x,Path(tmp)) for x in args.installers],"installed":installed()}
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
