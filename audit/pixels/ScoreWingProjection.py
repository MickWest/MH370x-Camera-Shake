"""Compare the differential left-right wing response to the first-order pinhole
prediction for pure camera tilt/pan about centered image axes. Read the data
and rigid-translation calibration produced by WingDifferential.py first.
"""
from pathlib import Path
import json
import argparse
import sys
import numpy as np
from ScoreImages import HERE, table, hp, make_signals

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--project',required=True,type=Path)
    args=parser.parse_args();sys.path.insert(0,str(args.project/'tools'))
    from ae_wiggle import wiggle
    w=make_signals(wiggle,np.arange(240),'2014')
    amp=json.loads((HERE/'TranslateStill.json').read_text())['parameters']
    g=amp['xgain']*w[:,1]+.0732*amp['ygain']*w[:,0]
    out={}
    for name in ('Drone','Vimeo'):
        path=HERE/f'Differential{name}.csv'
        if not path.is_file():continue
        tab=table('Differential'+name);f=tab['frame'].astype(int)
        for suffix in ('slope','groups'):
            # Center each constant reference at its training mean before taking
            # the median control at each frame.
            controls=np.column_stack([tab[k] for k in tab.dtype.names if k.startswith('still') and k.endswith('_'+suffix)])
            controls-=np.mean(controls[f<120],axis=0)
            y=tab['measured_'+suffix]-np.median(controls,axis=1)
            out[name+'_'+suffix]={}
            for lo,hi in ((int(f[0]),120),(120,240)):
                ind=(f>=lo)&(f<hi)
                A=np.apply_along_axis(hp,0,w[f[ind]])[7:-7]
                z=hp(g[f[ind]])[7:-7];obs=hp(y[ind])[7:-7]
                k=float(z@obs/(z@z));c=np.linalg.lstsq(A,obs,rcond=None)[0]
                if hi==120:gain=k;free=c
                p=gain*z;pf=A@free
                record={'constrained_gain':k,'unit_gains_free':c.tolist(),'gain_used':gain,
                        'diagnostic_focal_length_px':float(np.sqrt(-274.0*618/k)) if k<0 else None,
                        'centered_yaw_pitch_r':float(np.corrcoef(p,obs)[0,1]),'centered_yaw_pitch_r2':float(1-np.mean((obs-p)**2)/np.var(obs)),
                        'free_r':float(np.corrcoef(pf,obs)[0,1]),'free_r2':float(1-np.mean((obs-pf)**2)/np.var(obs)),
                        'rms_wobble_px':float(np.std(p)),'residual_rms_px':float(np.sqrt(np.mean((obs-p)**2))),
                        'observed_rms_px':float(np.std(obs)),'samples':len(obs)}
                out[name+'_'+suffix]['train' if hi==120 else 'test']=record
                print(name,suffix,lo,hi,record)
    (HERE/'WingProjection.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
