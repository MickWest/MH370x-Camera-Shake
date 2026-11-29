"""Profile the timeline clock jointly with phase, with the 12/13-Hz inputs held fixed.

python3 -B clock_profile.py REPOSITORY
Reports sensitivity to measured edge, time block, and a fitted subframe phase.
The objective is summed residual variance / observed detrended variance, one
term per edge. The clock is identifiable here only by fixing both frequencies.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize, minimize_scalar


def run(wiggle, table, column, window):
    raw = np.stack([table['wing_y'],table[column]],axis=1)
    frames = np.arange(240)
    chosen = (frames>=window[0]) & (frames<=window[1])
    raw=raw[chosen]
    t=frames[chosen]
    z=(t-t.mean())/120
    drift=np.stack((np.ones(len(t)),z,z**2),axis=1)
    baseline=raw - drift@np.linalg.lstsq(drift,raw,rcond=None)[0]
    def evaluate(rate, phase):
        time=(t+36+phase)/rate
        w=np.stack([wiggle(time,12,1,10,1),wiggle(time,13,1,11,2)],axis=1)
        d=np.hstack((drift,w))
        residual=raw - d@np.linalg.lstsq(d,raw,rcond=None)[0]
        return float(np.mean(np.mean(residual**2,axis=0)/np.mean(baseline**2,axis=0))),np.sqrt(np.mean(residual**2,axis=0))
    def best_at(rate):
        pars=minimize_scalar(lambda phase:evaluate(rate,phase)[0],bounds=(-.9,.9),method='bounded',options=dict(xatol=1e-9))
        loss,rms=evaluate(rate,pars.x)
        return dict(fps=float(rate),phase_frames=float(pars.x),mean_fractional_error=loss,rms_px=rms.tolist())
    fixed=[best_at(r) for r in [24000/1001,24]]
    joint=minimize(lambda vals:evaluate(*vals)[0], [23.98,.1],method='Nelder-Mead',
                   bounds=[(23.8,24.15),(-.9,.9)],options=dict(xatol=1e-9,fatol=1e-13))
    assert joint.success
    return dict(nose_column=column,frames=list(window),fixed_frequencies_hz=[12,13],
                each_fps_with_phase_fitted=fixed,best_common_fps_and_phase=best_at(joint.x[0]))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path)
    args=ap.parse_args()
    sys.path.insert(0,str(args.repo.resolve()/'tools'))
    from ae_wiggle import wiggle
    data=np.genfromtxt(args.repo/'data/measured_shake.csv',names=True,delimiter=',')
    print(json.dumps([run(wiggle,data,c,w) for c in ['nose_x','nose_x_robust']
                      for w in [(0,239),(0,119),(120,239),(0,59),(60,119),(120,179),(180,239)]],indent=2))
