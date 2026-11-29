"""Compare instantaneous and exposure-averaged 12/13-Hz predictions.

python3 -B shutter_audit.py REPOSITORY
Fit gains/intercept to first differences on frames 1..119. Freeze for differences
on 121..239. This tests the output of a simple uniform exposure average. It does
not reconstruct After Effects' spatial rendering or an original shutter setting.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize


FRAMES=np.arange(240)
NODES,WEIGHT=np.polynomial.legendre.leggauss(12)


def waveform(wiggle, fps, center, width):
    samples=(FRAMES[:,None]+36+center+NODES[None,:]*width/2)/fps
    series=np.stack([wiggle(samples,12,1,10,1)@WEIGHT/2,
                     wiggle(samples,13,1,11,2)@WEIGHT/2],axis=1)
    return np.diff(series,axis=0)


def test(wiggle,obs,params):
    x=waveform(wiggle,*params)
    d=np.column_stack((np.ones(len(x)),x))
    pred=d@np.linalg.lstsq(d[:119],obs[:119],rcond=None)[0]
    def statistics(sl):
        e=pred[sl]-obs[sl]
        return dict(rms_px=np.sqrt(np.mean(e**2,axis=0)).tolist(),
                    r=[np.corrcoef(obs[sl,i],pred[sl,i])[0,1] for i in (0,1)],
                    relative_mse=(np.mean(e**2,axis=0)/obs[sl].var(axis=0)).tolist())
    return dict(fps=float(params[0]),center_frames=float(params[1]),width_frames=float(params[2]),
                train=statistics(slice(0,119)),test=statistics(slice(120,None)))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path)
    args=ap.parse_args()
    sys.path.insert(0,str(args.repo.resolve()/'tools'))
    from ae_wiggle import wiggle
    data=np.genfromtxt(args.repo/'data/measured_shake.csv',names=True,delimiter=',')
    out={}
    for col in ('nose_x','nose_x_robust'):
        obs=np.diff(np.stack((data['wing_y'],data[col]),axis=1),axis=0)
        rows=[]
        fixed=[(24000/1001,0.,0.),(24000/1001,.1,0.),(24.,0.,0.),(24.,.25,0.),
               (24.,0.,.5),(24.,.25,.25),(24.,.25,.5),(24.,.25,.75)]
        for values in fixed:
            rows.append(test(wiggle,obs,values))
        def loss(params):
            return np.mean(test(wiggle,obs,params)['train']['relative_mse'])
        for rate in (24000/1001,24.):
            for free in ('center','center_width'):
                if free=='center':
                    res=minimize(lambda x:loss((rate,x[0],0.)), [.15], method='Nelder-Mead',
                                 bounds=[(-.5,.6)],options=dict(xatol=1e-7))
                    pars=(rate,res.x[0],0.)
                else:
                    res=minimize(lambda x:loss((rate,*x)), [.20,.5], method='Nelder-Mead',
                                 bounds=[(-.5,.6),(0,1.2)],options=dict(xatol=1e-7))
                    pars=(rate,*res.x)
                assert res.success
                result=test(wiggle,obs,pars)
                result['trained_parameters']=free
                rows.append(result)
        res=minimize(loss, [24.,.25,.5], method='Nelder-Mead',bounds=[(23.85,24.15),(-.5,.6),(0,1.2)],
                     options=dict(xatol=1e-7))
        assert res.success
        result=test(wiggle,obs,res.x)
        result['trained_parameters']='rate_center_width'
        rows.append(result)
        out[col]=rows
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
