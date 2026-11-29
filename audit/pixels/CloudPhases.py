"""Compare held-out cloud motion with the published phase and every integer start
in 0..8182. Use a single vertical wiggle, fixed sign, and apply identical
15-step high-pass filters independently to each 80-frame block. The fixed
blocks preserve gaps at shot boundaries used in ScoreImages.py.
"""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from ScoreImages import HERE, hp, table

def score(increments,offsets,obs,lo,hi):
    blocks=[]
    measured=[]
    for f in range(lo,hi,80):
        y=hp(obs[f:f+80]);idx=np.flatnonzero(np.isfinite(y));measured.extend(y[idx])
        valid=idx-7
        # Offset columns are replacement clocks for frame number 0. The rolling
        # mean uses exactly the same 7-sample support on either side as hp.
        i=offsets[:,None]+f+valid
        wr=np.lib.stride_tricks.sliding_window_view(increments,15)
        blocks.append(increments[i+7]-wr.mean(axis=1)[i])
    X=np.concatenate(blocks,axis=1)
    y=np.array(measured);y-=y.mean();X-=X.mean(axis=1)[:,None]
    r=(X@y)/np.sqrt(np.sum(X*X,axis=1)*np.sum(y*y))
    return dict(valid_steps=len(y),r=float(r[36]),sign_rank=int(1+np.sum(r>r[36])),
                absolute_rank=int(1+np.sum(abs(r)>abs(r[36]))),num_starts=len(r),
                largest_wrong_abs=float(np.max(abs(np.delete(r,36)))))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,required=True);args=ap.parse_args()
    sys.path.insert(0,str(args.project/'tools'))
    from ae_wiggle import wiggle
    obs=table('CloudTiles');offsets=np.arange(8183);clock=np.arange(-1,9300)/(24000/1001)
    out={}
    for version in ('2014','2026'):
        g=np.diff(wiggle(clock,12,1,10,1,0,version=version))
        for sigma in ('4','9'):
            for lo,hi in ((240,640),(640,960)):
                k=f'{version}_sigma{sigma}_{lo}_{hi-1}'
                out[k]=score(g,offsets,obs['dy'+sigma],lo,hi)
                print(k,out[k],flush=True)
    (HERE/'CloudPhases.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
