"""Compare small, reproducibly selected byte ranges of the two Adobe-hosted installers.
Usage: python3 -B CheckAdobeSamples.py /path/to/12.2.1.dmg /path/to/13.2.dmg
Only exact HTTP 206 Content-Range responses count. Does not download full files.
"""
import hashlib
import json
from pathlib import Path
import random
import sys
from urllib.request import Request, urlopen

SAMPLE = 4096
results = []
for version, local in zip(("12.x","13.x"), map(Path, sys.argv[1:]), strict=True):
    length = local.stat().st_size
    url = f"https://download.adobe.com/pub/adobe/aftereffects/mac/{version}/{local.name}"
    with urlopen(Request(url,method="HEAD"),timeout=15) as response:
        header_length = int(response.getheader("Content-Length"))
        last_modified = response.getheader("Last-Modified")
    randomizer = random.Random(201412)
    offsets = [0, *sorted(randomizer.sample(range(SAMPLE,length-2*SAMPLE),2)), length-SAMPLE]
    ranges = []
    with local.open("rb") as source:
        for i in offsets:
            # The query key also separates ranges in intermediaries' caches.
            req = Request(url+f"?range_start={i}", headers={"Accept-Encoding":"identity","Range":f"bytes={i}-{i+SAMPLE-1}"})
            with urlopen(req,timeout=20) as response:
                want = f"bytes {i}-{i+SAMPLE-1}/{length}"
                control = (response.status == 206 and response.getheader("Content-Range")==want)
                data = response.read(SAMPLE)
                source.seek(i)
                ranges.append({"start":i, "range_header_correct":control,"matching":control and data==source.read(SAMPLE),
                               "control_header":response.getheader("Content-Range"),"sha256":hashlib.sha256(data).hexdigest()})
    results.append({"url":url,"last_modified":last_modified,"remote_bytes":header_length,"local_bytes":length,"samples":ranges})
print(json.dumps(results,indent=2))
