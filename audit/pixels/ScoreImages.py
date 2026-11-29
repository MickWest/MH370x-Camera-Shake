"""Score the frozen README expressions against the alternative measurements.
Fit pixel gains/intercepts on frames 0-119 only; retain them for all other data.
Run after MeasureImages.py. Only the signal generator is imported from the project.
"""
import argparse
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
def table(name):
    return np.genfromtxt(HERE/(name+'.csv'),delimiter=',',names=True)
def corr(x,y):
    return float(np.corrcoef(x,y)[0,1])
def score(y,pred,lo,hi):
    inds=np.arange(lo,hi)
    mask=np.isfinite(y[inds]) & np.isfinite(pred[inds])
    t=inds[mask];err=y[t]-pred[t]
    if len(t)<3 or np.std(y[t])<1e-12 or np.std(pred[t])<1e-12:
        return dict(n=len(t),r=None,rmse=None,predictive_r2=None,mean_error=None)
    return dict(n=len(t),r=corr(y[t],pred[t]),rmse=float(np.mean(err**2)**.5),
                predictive_r2=1-float(np.mean(err**2)/np.var(y[t])),
                mean_error=float(np.mean(err)))
def make_signals(wiggle,frames,version):
    t=(frames+36)/(24000/1001)
    return np.column_stack([wiggle(t,12,1,10,1,0,version=version),wiggle(t,13,1,11,2,0,version=version)])
def train(y,A):
    t=np.isfinite(y)&np.isfinite(A).all(axis=1)
    return np.linalg.lstsq(A[t],y[t],rcond=None)[0]
def edges(drone,vimeo,wiggle):
    results={}
    t=np.arange(240)
    for name,measured in [('Drone',drone),('Vimeo',vimeo)]:
        if measured is None:continue
        # Score physical edge displacement, retaining the mean plus a constant gain for
        # each wiggle. The training gains apply in the later segment without a drift refit.
        for ver in ('2014','2026'):
            A=np.column_stack([np.ones(240),make_signals(wiggle,t,ver)])
            for k in ('wing','nose','nose_upper','nose_lower'):
                obs=measured[k][:240]
                co=train(obs[:120],A[:120]);pred=A@co
                result=dict(coeffs=co.tolist(),train=score(obs,pred,0,120),test=score(obs,pred,120,240),all_frames=score(obs,pred,0,240))
                if name=='Drone' and ver=='2014':
                    result['frames_34_39_residual']=(obs[34:40]-pred[34:40]).tolist()
                    result['odd_minus_even_px']=float(obs[1::2].mean()-obs[::2].mean())
                    result['pred_odd_minus_even_px']=float(pred[1::2].mean()-pred[::2].mean())
                results[name+'_'+ver+'_'+k]=result
    return results
def hp(x):
    # A centered 15-sample running mean rejects locally varying pan velocity. Each
    # temporal block has a 7-sample margin; no filtering across train/test boundaries.
    where=np.nonzero(np.isfinite(x))[0]
    if len(where)==0:return np.full_like(x,np.nan)
    full=np.interp(np.arange(len(x)),where,x[where])
    smooth=np.convolve(full,np.ones(15)/15,mode='same')
    ret=x-smooth;ret[:7]=np.nan;ret[-7:]=np.nan
    return ret
def clouds(drone,wiggle):
    intervals=[(1,120),(120,240),(240,320),(320,400),(400,480),(480,560),(560,640),(640,720),(720,800),(800,880),(880,960)]
    y=np.column_stack([drone['cloud_dx'],drone['cloud_dy']])
    prev=make_signals(wiggle,np.arange(len(y))-1,'2014')
    d=make_signals(wiggle,np.arange(len(y)),'2014')-prev
    out={}
    for lo,hi in intervals:
        if hi>len(y):continue
        A=np.apply_along_axis(hp,0,d[lo:hi])
        obs=np.apply_along_axis(hp,0,y[lo:hi])
        if lo==1:co=np.column_stack([train(obs[:,k],A) for k in range(2)])
        pred=A@co
        out[f'{lo}-{hi-1}']={'features_median':float(np.nanmedian(drone['features'][lo:hi])),
                               'valid_tile_median':float(np.nanmedian(drone['tiles'][lo:hi])),
                               'dx':score(obs[:,0],pred[:,0],0,len(obs)),'dy':score(obs[:,1],pred[:,1],0,len(obs))}
    out['train_coefficients_wiggle_to_dx_dy']=co.tolist()
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True,type=Path);args=ap.parse_args()
    sys.path.insert(0,str(args.project/'tools'))
    from ae_wiggle import wiggle
    drone=table('Drone')
    vimeo=table('Vimeo') if (HERE/'Vimeo.csv').exists() else None
    result=dict(edge=edges(drone,vimeo,wiggle),cloud_sparse=clouds(drone,wiggle))
    tile=table('CloudTiles')
    for s in ('4','9'):
        r={'cloud_dx':tile['dx'+s],'cloud_dy':tile['dy'+s],'features':tile['quality'+s],'tiles':tile['n'+s]}
        cr=clouds(r,wiggle)
        for x in cr.values():
            if isinstance(x,dict):x['median_template_ncc']=x.pop('features_median')
        result['cloud_templates_sigma'+s]=cr
    (HERE/'ImageResults.json').write_text(json.dumps(result,indent=2)+'\n')
    for k,r in result['edge'].items():
        print(k,'all, train, test r, test predictive R2, test rms',
              *['%.3f'%x for x in (r['all_frames']['r'],r['train']['r'],r['test']['r'],r['test']['predictive_r2'],r['test']['rmse'])])
    for method,blocks in result.items():
        if method=='edge':continue
        for k,r in blocks.items():
            if isinstance(r,dict):print(method,k,'valid n, dx,dy corr.,R2,valid tiles',r['dy']['n'],
                *['%.3f'%x if x is not None else '-' for x in (r['dx']['r'],r['dy']['r'],r['dx']['predictive_r2'],r['dy']['predictive_r2'],r['valid_tile_median'])])
if __name__=='__main__':main()
