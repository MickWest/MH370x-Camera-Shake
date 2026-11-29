"""Search the genuine third components omitted by the public grid and examine near misses.

python3 -B extended_grid.py REPO --table PATH_TO_PUBLIC_SEARCH_FULL_CSV
Third components use all of the public first-traversal start windows. For near
misses, test later integer samples of the same peaks within three hours. The
near-miss search is intentionally targeted, so its maximum is a lower bound.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import oaconvolve

from search_null import B, FPS, FREQUENCIES, N, faces


def third_line(g,p,prop,seed):
    a = prop/7.3923+0.17312
    b = 2/2.5271+seed*0.3373+0.47512
    z = np.arange(B)
    slopes, offsets = np.zeros(B),np.zeros(B)
    for x, wx, dx in faces(a):
        for y, wy, dy in faces(b):
            vec = g[(p[p[x]+y]+z)%B]
            slopes += wx*wy*vec[:,2]
            offsets += wx*wy*(dx*vec[:,0]+dy*vec[:,1])
    return np.r_[slopes,slopes[0]]*3,np.r_[offsets,offsets[0]]*3


def part_search(g,p,normalized,wiggle):
    from search_null import sequence
    peaks = {}
    max_error = 0
    for name, prop, seeds in [('scale',4,200),('orientation',28,200),('position',3,300),('anchor',2,300)]:
        vals = [[0,None],[0,None]]
        for seed in range(0,seeds+1):
            line = third_line(g,p,prop,seed)
            for f in FREQUENCIES:
                for fps in FPS:
                    count = int(B*float(fps)/f)
                    seq = sequence(line,seed,f,fps,count+N-1)
                    if f==13 and fps==FPS[0] and seed in (0,2,seeds):
                        k=np.arange(0,len(seq),83)
                        max_error=max(max_error,float(np.abs(wiggle(k/float(fps),f,1,prop,seed,2)-seq[k]).max()))
                    sums=np.r_[0,np.cumsum(seq)]
                    sqs=np.r_[0,np.cumsum(seq**2)]
                    sd=np.sqrt(np.maximum((sqs[N:]-sqs[:-N])/N - ((sums[N:]-sums[:-N])/N)**2,1e-12))
                    for axis in (0,1):
                        r=oaconvolve(seq,normalized[:,axis][::-1], mode='valid')/(sd*N)
                        idx=int(np.argmax(np.abs(r)))
                        if abs(r[idx])>abs(vals[axis][0]):
                            vals[axis]=[float(r[idx]),dict(seed=seed,fps=str(fps),frequency=f,start=idx)]
        print('Finished omitted component',name,file=sys.stderr,flush=True)
        peaks[name]=dict(settings=(seeds+1)*len(FREQUENCIES)*len(FPS),best_signed_r_wing_nose=vals)
    assert max_error<1e-8
    return dict(max_wiggle_error=max_error,by_property=peaks)


def refine(table,wiggle,unit,count):
    with table.open() as src:
        rows=list(csv.DictReader(src))
    results={}
    for i, (ax,freq,sd) in enumerate([('updown',12.,1),('leftright',13.,2)]):
        def related(row):
            ratio=(float(row['freq'])/float(row['fps']))/(freq/23.976)
            return abs(ratio-1)<.003 and abs(int(row['seed'])-sd)<=1
        subset=[r for r in rows if not related(r)]
        col='r_'+ax
        subset.sort(key=lambda row: -abs(float(row[col])))
        best=[]
        for row in subset[:count]:
            fps={23.976:24000/1001,29.97:30000/1001}.get(float(row['fps']),float(row['fps']))
            f=float(row['freq'])
            per=B*fps/f
            base=int(row['start_'+ax])
            possible=np.rint(base+np.arange(math.ceil(10800*fps/per)+1)*per).astype(int)
            candidates=np.unique(possible[:,None]+np.arange(-1,2))
            candidates=candidates[(candidates>=0)&(candidates<10800*fps)]
            prop={'x-rotation':10,'y-rotation':11,'z-rotation':5,'scale':4,'zoom':12,'orientation':28,'position':3,'anchor':2}[row['property']]
            v=wiggle((candidates[:,None]+np.arange(N))/fps,f,1,prop,int(row['seed']),int(row['part']))
            scores=(v@unit[:,i])/(N*v.std(axis=1))
            j=int(np.argmax(np.abs(scores)))
            best.append(dict(original_r=float(row[col]),score=float(scores[j]),start=int(candidates[j]),
                             property=row['property'],part=int(row['part']),frequency=f,fps=fps,seed=int(row['seed'])))
        best.sort(key=lambda r:-abs(r['score']))
        results[ax]=dict(selected=len(best),original_max_abs_r=abs(float(subset[0][col])),top=best[:8])
    return results


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path)
    ap.add_argument('--table',type=Path)
    ap.add_argument('--near-misses',type=int,default=2000)
    ap.add_argument('--third-components',action='store_true')
    args=ap.parse_args()
    sys.path.insert(0,str(args.repo.resolve()/'tools'))
    from ae_wiggle import wiggle,tables
    data=np.genfromtxt(args.repo/'data/measured_shake.csv',names=True,delimiter=',')
    raw=np.stack([data['wing_y'],data['nose_x']],axis=1)
    t=np.arange(N)/N
    poly=np.stack([np.ones(N),t,t**2],axis=1)
    unit=raw-poly@np.linalg.lstsq(poly,raw,rcond=None)[0]
    unit/=unit.std(axis=0)
    out={}
    if args.table:
        out['later_near_misses']=refine(args.table,wiggle,unit,args.near_misses)
    if args.third_components:
        out['third_components']=part_search(*tables('2014'),unit,wiggle)
    print(json.dumps(out,indent=2))
