"""Check the numerical machine code in two documented libraries using a bounded x86-64 CPU emulator.

Usage: python3 -B CompareExecutableNoise.py --mac13 /path/to/BEE.dylib --win12 /path/to/BEE.dll
Requires Python 3, NumPy and Unicorn 2. Nothing is loaded into any Adobe application.
The Mac 13.2 debug-database return is supplied explicitly. The Win12 CRT sqrt is
provided by Python. Every table draw, conversion, scaling and interpolation runs
through the actual library machine instructions in a fresh emulated memory image.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import struct

import numpy as np
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_CODE, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE
from unicorn.x86_const import (UC_X86_REG_BL, UC_X86_REG_RIP, UC_X86_REG_RSP, UC_X86_REG_RSI,
                               UC_X86_REG_RDI, UC_X86_REG_RCX, UC_X86_REG_RDX, UC_X86_REG_XMM0)
from CheckGenerator import FPS, noise

WORK = 0x2000000
END = WORK + 0x20000
DIGEST = {
    "windows": "ac77e0ba4f12a0f681d466d17864403b60fe2339e1c3d64b32ecb23dc8ff090b",
    "mac": "f34bac58d0ad58a37aed35f8394118aa04e1cb16f171456c147acf6ad96efa0a",
}


def align(length):
    return (length+4095)&~4095


def map_mac(vm, data):
    count = struct.unpack_from("<I",data,16)[0]
    pos = 32
    for i in range(count):
        cmd, size = struct.unpack_from("<II",data,pos)
        if cmd == 0x19:
            name, addr, extent, offset, used = struct.unpack_from("<16sQQQQ",data,pos+8)
            if name.rstrip(b"\0") in (b"__TEXT", b"__DATA"):
                perm = UC_PROT_EXEC if name.startswith(b"__TEXT") else UC_PROT_WRITE
                vm.mem_map(addr,align(extent),UC_PROT_READ|perm)
                vm.mem_write(addr,data[offset:offset+used])
        pos += size


def map_windows(vm,data):
    pe, = struct.unpack_from("<I",data,60)
    sections, = struct.unpack_from("<H",data,pe+6)
    optlen, = struct.unpack_from("<H",data,pe+20)
    base, = struct.unpack_from("<Q",data,pe+48)
    for i in range(sections):
        pos = pe+24+optlen+i*40
        name = data[pos:pos+8].rstrip(b"\0")
        if name not in (b".text",b".data",b".rdata"):
            continue
        extent,rva,byte_count,offset = struct.unpack_from("<4I",data,pos+8)
        perm = {b".text":UC_PROT_EXEC, b".data":UC_PROT_WRITE, b".rdata":0}[name]
        vm.mem_map(base+rva,align(max(extent,byte_count)),UC_PROT_READ|perm)
        vm.mem_write(base+rva,data[offset:offset+byte_count])


def check(data, system, old):
    assert hashlib.sha256(data).hexdigest()==DIGEST[system]
    vm = Uc(UC_ARCH_X86,UC_MODE_64)
    hook_counts = {"preference_result_supplied":0,"sqrt_calls":0}
    if system=="mac":
        map_mac(vm,data)
        def supply_option(guest,addr,sz,user_data):
            guest.reg_write(UC_X86_REG_BL,int(old))
            guest.reg_write(UC_X86_REG_RIP,0xcff5e)
            hook_counts["preference_result_supplied"] += 1
        vm.hook_add(UC_HOOK_CODE,supply_option,begin=0xcff15,end=0xcff15)
        arg0,arg1,start = UC_X86_REG_RDI,UC_X86_REG_RSI,0xcfef0
    else:
        map_windows(vm,data)
        def float_sqrt(guest,addr,sz,user_data):
            reg = guest.reg_read(UC_X86_REG_XMM0)
            x = struct.unpack("<d",struct.pack("<Q",reg & (2**64-1)))[0]
            result = struct.unpack("<Q",struct.pack("<d",math.sqrt(x)))[0]
            guest.reg_write(UC_X86_REG_XMM0,(reg >> 64 << 64) | result)
            sp = guest.reg_read(UC_X86_REG_RSP)
            ptr, = struct.unpack("<Q",guest.mem_read(sp,8))
            guest.reg_write(UC_X86_REG_RSP,sp+8)
            guest.reg_write(UC_X86_REG_RIP,ptr)
            hook_counts["sqrt_calls"] += 1
        vm.hook_add(UC_HOOK_CODE,float_sqrt,begin=0x830ad0,end=0x830ad0)
        arg0,arg1,start = UC_X86_REG_RCX,UC_X86_REG_RDX,0x4dd660
    vm.mem_map(WORK,0x10000,UC_PROT_READ|UC_PROT_WRITE)
    vm.mem_map(END,0x1000,UC_PROT_EXEC)
    def go(point):
        stack = WORK + 0x8008
        vm.mem_write(stack,struct.pack("<Q",END))
        vm.mem_write(WORK,struct.pack("<3d",*point))
        vm.mem_write(WORK+32,struct.pack("<d",math.nan))
        vm.reg_write(UC_X86_REG_RSP,stack)
        vm.reg_write(arg0,WORK)
        vm.reg_write(arg1,WORK+32)
        vm.emu_start(start,END,count=1_000_000)
        assert vm.reg_read(UC_X86_REG_RIP)==END
        return struct.unpack("<d",vm.mem_read(WORK+32,8))[0]
    rng = np.random.default_rng(1370)
    xyz = rng.uniform(-16000,16000,(3,4096))
    n = np.arange(36,276)/FPS
    def points(hz, prop, seed):
        return np.stack([hz*(n+.761234)+seed*.5123,np.full(240,seed*.3373+.47512),np.full(240,prop/7.3923+.17312)])
    both = np.concatenate([xyz,points(12,10,1),points(13,11,2)],axis=1)
    actual = np.array([go(p) for p in both.T])
    target = noise(both,old)
    other = noise(both,not old)
    diff = abs(actual-target)
    assert np.max(diff)<2e-13
    return {
        "tested_sha256":DIGEST[system],"unsigned_mode":old,"random_points":4096,"case_points":480,
        "largest_difference_random":float(max(diff[:4096])),"largest_difference_case":float(max(diff[4096:])),
        "rms_error_other_mode":float(np.mean((actual-other)**2)**.5),"host_calls":hook_counts,
    }


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--mac13",type=Path)
    cli.add_argument("--win12",type=Path)
    args = cli.parse_args()
    if not args.mac13 and not args.win12:
        cli.error("Supply at least one of --mac13 or --win12.")
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        cli.error("Use Linux for this comparison. The native macOS arm64 Unicorn 2.1.4 engine crashed during initialization on the audit machine.")
    out = {}
    if args.mac13:
        data = args.mac13.read_bytes()
        out["mac_13.2_legacy"] = check(data,"mac",True)
        out["mac_13.2_default"] = check(data,"mac",False)
    if args.win12:
        out["win_12.2.1"] = check(args.win12.read_bytes(),"windows",True)
    print(json.dumps(out,indent=2))

if __name__=="__main__":
    main()
