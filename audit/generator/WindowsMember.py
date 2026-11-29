"""Read the Adobe 12.2.1 Windows ZIP manifest and stream to its BEE.dll member only.

Temporary output path argument required for static inspection. Outer archive holds
a deflated ZIP; extraction stops immediately after the needed inner entry.
"""
import binascii
import hashlib
import json
from pathlib import Path
import sqlite3
import struct
import sys
from urllib.request import Request, urlopen
import zlib

URL = "https://download.adobe.com/pub/adobe/aftereffects/win/12.x/AfterEffects_CC_12_2_1_ftr.zip"
HEADER = struct.Struct("<IHHHHHIIIHH")


def parse_local(data):
    fields = HEADER.unpack_from(data)
    assert fields[0] == 0x04034b50 and not fields[2] & 8
    n, ex = fields[-2:]
    return HEADER.size+n+ex, fields, data[HEADER.size:HEADER.size+n].decode()


def read_range(low, high, total):
    req = Request(URL+f"?range_start={low}&range_end={high}",headers={"Range":f"bytes={low}-{high}","Accept-Encoding":"identity"})
    with urlopen(req, timeout=30) as result:
        assert result.status==206 and result.getheader("Content-Range")==f"bytes {low}-{high}/{total}"
        buf = result.read(high-low+1)
        assert len(buf)==high-low+1
        return buf


def extract(to_path):
    with urlopen(Request(URL,method="HEAD"),timeout=15) as remote:
        length = int(remote.getheader("Content-Length"))
    # Locate the two outer members by their central directory entries.
    low = max(0,length-65536)
    directory = read_range(low,length-1,length)
    eocd = directory.rindex(b"PK\x05\x06")
    count = struct.unpack_from("<H",directory,eocd+10)[0]
    pos = struct.unpack_from("<I",directory,eocd+16)[0] - low
    members = {}
    for i in range(count):
        assert directory[pos:pos+4] == b"PK\x01\x02"
        n, ex, com = struct.unpack_from("<HHH",directory,pos+28)
        name = directory[pos+46:pos+46+n].decode()
        if "/AdobeAfterEffects12AllTrial-" in name:
            members[Path(name).name] = (struct.unpack_from("<I",directory,pos+42)[0], struct.unpack_from("<I",directory,pos+20)[0])
        pos += 46+n+ex+com
    start, compressed = members["Install.db"]
    payload = read_range(start,start+compressed+256,length)
    n, spec, _ = parse_local(payload)
    manifest = zlib.decompress(payload[n:n+compressed],-15)
    assert (binascii.crc32(manifest)&0xffffffff) == spec[6]
    with sqlite3.connect(":memory:") as db:
        db.deserialize(manifest)
        source, destination = db.execute("select source,destination from InstallFile where lower(destination) like '%bee.dll'").fetchone()
        wanted = source.rsplit("\\",1)[1]
    start, compressed = members["Assets1_1.zip"]
    outer_head = read_range(start,start+1023,length)
    n, spec, _ = parse_local(outer_head)
    assert spec[3] == 8
    buf = bytearray()
    inflate = zlib.decompressobj(-15)
    downloaded = 0
    for low in range(start+n,start+n+compressed,2**20):
        high = min(low+2**20 - 1, start+n+compressed-1)
        buf.extend(inflate.decompress(read_range(low,high,length)))
        downloaded += high-low+1
        if downloaded > 64*2**20:
            raise RuntimeError("Reached transfer cap before finding DLL")
        while len(buf) >= HEADER.size:
            n, spec, name = parse_local(buf)
            if len(buf) < n + spec[7]:
                break
            if name == wanted:
                assert spec[3] == 8
                bee = zlib.decompress(buf[n:n+spec[7]],-15)
                assert len(bee)==spec[8] and (binascii.crc32(bee)&0xffffffff)==spec[6]
                to_path.write_bytes(bee)
                return {"source_url":URL,"package_bytes":length,"outer_payload_bytes_transferred":downloaded,
                        "install_row":[source,destination],"inner_crc32":hex(spec[6]),"bee_bytes":len(bee),
                        "bee_sha256":hashlib.sha256(bee).hexdigest(),"file_signature":bee[:2].decode()}
            del buf[:n+spec[7]]
    raise RuntimeError("DLL missing")


if __name__ == "__main__":
    print(json.dumps(extract(Path(sys.argv[1])),indent=2))
