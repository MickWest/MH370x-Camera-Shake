"""Predict edge measurements by translating a still frame in 2D, with two wiggles.
Inputs: public drone file, the public generator and the outputs of MeasureImages.py.
"""
import argparse
import json
import sys
from pathlib import Path
import cv2
import numpy as np
from MeasureImages import EdgeRegister, source_frames
from ScoreImages import HERE, make_signals, score, table

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',required=True,type=Path)
    args=parser.parse_args();sys.path.insert(0,str(args.project/'tools'))
    from ae_wiggle import wiggle
    _,image=next(source_frames(args.project/'videos/drone.mp4',0,1))
    reg=EdgeRegister(image)
    def move(dx,dy):
        matrix=np.array([[1,0,dx],[0,1,dy]],np.float32)
        return np.array(reg.evaluate(cv2.warpAffine(image,matrix,(1280,720),flags=cv2.INTER_CUBIC)))
    # Calibrate pixels returned by the tracker for a 1px pure x or y translation.
    # The median nose edge is allowed to respond to a y translation because it slopes.
    jac=np.column_stack([(move(1,0)-move(-1,0))/2,(move(0,1)-move(0,-1))/2])
    raw=table('Drone')
    frames=np.arange(240)
    u,v=make_signals(wiggle,frames,'2014').T
    # Fit exactly two 2D-translation gains and two 2D origin offsets to the
    # wing and median nose in the training frames. Rasterize each later frame.
    A=np.stack([np.column_stack([np.repeat(jac[k,0],240),np.repeat(jac[k,1],240),
                                 jac[k,0]*v,jac[k,1]*u]) for k in (0,1)])
    B=np.stack([raw[k][0:120] for k in ('wing','nose')])
    x0,y0,sx,sy=np.linalg.lstsq(A[:,:120].reshape(-1,4),B.reshape(-1),rcond=None)[0]
    pred=np.stack([move(x0+sx*v[f],y0+sy*u[f]) for f in frames])
    result=dict(jacobian=jac.tolist(),parameters={'x0':x0,'y0':y0,'xgain':sx,'ygain':sy},edges={})
    for i,k in enumerate(('wing','nose','nose_upper','nose_lower')):
        result['edges'][k]=dict(train=score(raw[k],pred[:,i],0,120),
                                test=score(raw[k],pred[:,i],120,240))
    (HERE/'TranslateStill.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
