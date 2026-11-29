"""Reconstruct both noise tables and compare with the saved Adobe dump and edge data.

Run: python3 -B CheckGenerator.py /path/to/MH370x-Camera-Shake
Independent implementation. Reads the public data files, imports no project code.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import hashlib
import json
import re
import sys

import numpy as np

SIZE = 4096
FPS = 24000 / 1001


@lru_cache
def tables(old):
    # Low 13 bits alone determine all table entries, including the shuffle.
    state = 0x496347CD % 8192
    def step():
        nonlocal state
        state = (1103515245 * state + 12345) % 8192
        return state
    xyz = np.array([step() - 4096 for _ in range(SIZE * 3)]).reshape(-1, 3)
    if old:
        xyz = xyz % (2**32)
    grad = xyz / np.linalg.norm(xyz, axis=1)[:, None]
    perm = np.arange(SIZE)
    for i in reversed(range(1, SIZE)):
        j = step() % SIZE
        perm[i], perm[j] = perm[j], perm[i]
    return grad, perm


def noise(xyz, old, literal=False):
    grad, perm = tables(old)
    origin = np.trunc(xyz + 65536.).astype(np.int64)
    local = xyz + 65536. - origin
    ramp = local**2 * (3. - 2. * local)
    value = np.zeros(xyz.shape[1])
    for corner in product((0,1), repeat=3):
        corner = np.asarray(corner)[:,None]
        x, y, z = (origin + corner) % SIZE
        index = (perm[(perm[x] + y) % SIZE] + z) % SIZE
        if literal:
            index = perm[index]
        value += np.sum(grad[index].T * (local-corner), axis=0) * np.prod(np.where(corner, ramp, 1-ramp), axis=0)
    return (3. if old else 2.4)*value


def sample(t, freq, amp, prop, seed, dim=0, old=True, literal=False, octaves=1, mult=.5):
    # Direct eight-corner sum, no nested interpolation or doubled arrays.
    a = np.full_like(t, prop / 7.3923 + 0.17312, dtype=float)
    b = np.full_like(t, dim / 2.5271 + seed * 0.3373 + 0.47512, dtype=float)
    c = freq * (t + 0.761234) + seed * 0.5123
    total = np.zeros_like(t, dtype=float)
    for octave in range(octaves):
        along = c * (2**octave)
        xyz = np.stack(((along, b, a), (a, along, b), (a, b, along))[dim])
        total += amp * mult**octave * noise(xyz,old,literal)
    return total


def prop_id(path, indices):
    names = path.split("/")
    fixed = {"ADBE Position": 3, "ADBE Scale": 4, "ADBE Rotate Z": 5, "ADBE Opacity": 6,
             "ADBE Rotate X": 10, "ADBE Rotate Y": 11, "ADBE Orientation": 28}
    if names[-1] in fixed:
        return fixed[names[-1]]
    if names[0] == "ADBE Effect Parade":
        _, effect, parameter = map(int, indices.split("/"))
        return 639 + 128*(effect-1) + parameter
    assert names[-1] == "ADBE Anchor Point"
    value = 1
    for name in names:
        value = (50*value + sum(i*ord(c) for i,c in enumerate(name[1:]))) % 2**32
    return value


def dump_result(path, literal):
    maxima, engine_series, engine_prefixes = [], {}, {}
    scalar_count = 0
    for line in path.read_text().splitlines():
        if line.startswith("#") or not line.strip() or "\tNOTE" in line:
            continue
        eng, comp, fps, layer, name, start, prop, indices, expr, base, *frames = line.split("\t")
        native = np.array([list(map(float, row.split(","))) for row in frames])
        scalar_count += native.size
        key = (comp.split("_",1)[1], layer, name, prop, indices, expr)
        engine_series.setdefault(key, []).append(frames)
        engine_prefixes.setdefault(eng, set()).add(key)
        base = np.fromstring(base, sep=",")
        t = np.arange(len(frames)) / round(float(fps),3)
        if "posterizeTime" in expr:
            t = np.floor(t*12+1e-12)/12
        if "time * 2" in expr:
            t *= 2
        args = re.search(r"wiggle\((.*)\)",expr).group(1).split(",")
        hz, amp = map(float, args[:2])
        octaves = int(args[2]) if len(args)>2 else 1
        mult = float(args[3]) if len(args)>3 else .5
        seed = 7 if "seedRandom" in expr else int(layer)-1
        active_dims = len(base) if name in ("s_3d","cam","rig_cam") else min(2, len(base))
        guess = np.broadcast_to(base, native.shape).copy()
        for d in range(active_dims):
            guess[:,d] += sample(t, hz, amp, prop_id(prop,indices),seed,d,False,literal,octaves,mult)
        if prop.endswith("Opacity"):
            guess = np.clip(guess,0,100)
        elif prop.endswith("Orientation"):
            guess %= 360
        maxima.append(np.max(np.abs(guess - native)).item())
    return {"rows":len(maxima), "scalar_values":scalar_count, "distinct_expression_cases":len(engine_series),
            "identical_pairs_across_engines":sum(len(v)==2 and v[0]==v[1] for v in engine_series.values()),
            "rows_within_0.000002":sum(x<=.000002 for x in maxima),"max_absolute_error":max(maxima)}


def fit(y, x):
    n = np.linspace(-1,1,len(y))
    design = np.column_stack([x,np.ones_like(y),n,n*n])
    coef = np.linalg.lstsq(design,y,rcond=None)[0]
    adjusted = y - design[:,2:] @ coef[2:]
    return float(np.corrcoef(adjusted,design[:,:2]@coef[:2])[0,1])


def traces(t, old, literal, rate_factor=1.):
    return np.column_stack([sample(t, hz*rate_factor, 1., p, s, old=old, literal=literal)
                            for hz,p,s in ((12.,10,1),(13.,11,2))])


def main(root):
    dump = root / "aftereffects/wiggle_dump.txt"
    data = np.genfromtxt(root/"data/measured_shake.csv",delimiter=",",names=True)
    t = (np.arange(240)+36)/FPS
    result = {"dump_sha256":hashlib.sha256(dump.read_bytes()).hexdigest(), "timelines":{}, "video":{}, "dump":{}}
    for lookup, literal in [("binary",False),("as_written",True)]:
        result["dump"][lookup] = dump_result(dump,literal)
        for version, old in [("2014",True),("2026",False)]:
            x = traces(t,old,literal)
            result["video"][version+"_"+lookup] = {
                "wing_r":fit(data["wing_y"],x),"nose_r":fit(data["nose_x"],x),
                "first_eight_tilt":list(np.round(x[:8,0],6))}
    baseline = traces(t,True,False)
    result["periodic_seed_aliases"] = {}
    for axis, (hz, prop, seed) in enumerate(((12,10,1),(13,11,2))):
        alias = seed+40960000
        shifted = sample(t,hz,1.,prop,alias)
        result["periodic_seed_aliases"][str(alias)] = float(np.max(abs(shifted-baseline[:,axis])))
    for new_rate, start, label in ((24., 36, "same_start_24"), (30.,0,"zero_start_30")):
        ratio = new_rate/FPS
        base_time = (np.arange(240)+start)/new_rate
        # Effective time can be supplied as wiggle's fifth argument.
        shift_seconds = (36/FPS + .761234)/ratio - .761234 - start/new_rate
        alt = traces(base_time+shift_seconds, True,False,ratio)
        result["timelines"][label] = {"rate":new_rate, "start":start, "frequency":[12*ratio,13*ratio],
            "time_argument_offset_s":shift_seconds, "max_waveform_difference":float(np.max(np.abs(alt-baseline)))}
    k = np.linspace(-1,1,240)
    design = np.column_stack([baseline,np.ones(240),k,k*k])
    gains = np.linalg.lstsq(design,data['wing_y'],rcond=None)[0][:2]
    result["parity_with_frozen_2014_gains"] = {"gains":gains.tolist()}
    for old, label in ((True,"unsigned"), (False,"signed")):
        trace = traces(np.arange(8183+239)/FPS,old,False) @ gains
        odd_minus_even = np.convolve(trace,(-1.)**np.arange(240)/120,"valid")
        result["parity_with_frozen_2014_gains"][label] = {
            "start36":float(odd_minus_even[36]), "max_abs_first_8183_joint_starts":float(np.max(abs(odd_minus_even))),
            "starts_abs_step_at_least_0.583":int(np.count_nonzero(abs(odd_minus_even)>=.583))}
    # A nonstandard but admissible floating-point comp rate and frequencies also give
    # a different integer start with default t=time, even without a time argument.
    new_rate = FPS+5/.761234
    alt = traces((np.arange(240)+31)/new_rate,True,False,new_rate/FPS)
    result["timelines"]["default_time_31"]={"rate":new_rate,"start":31,"frequency":[f*new_rate/FPS for f in (12,13)],
        "time_argument_offset_s":0,"max_waveform_difference":float(np.max(np.abs(alt-baseline)))}
    print(json.dumps(result,indent=2))

if __name__ == "__main__":
    main(Path(sys.argv[1]))
