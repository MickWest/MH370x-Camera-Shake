"""Measure changes in wing slope and calibrate responses to a translated still.
Run the airframe measurements and TranslateStill.py first. Supply --vimeo to
measure a synchronized second encode. Fresh H.264 controls use FFmpeg/libx264.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import sys
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d
from ScoreImages import HERE, hp, make_signals, table

W, H = 1280,720
SIZE = W*H*3//2
PUBLIC_COLUMNS = np.arange(200,1100,8)
COLUMNS = np.arange(185,1100,6)
LEFT = COLUMNS<=485
RIGHT = COLUMNS>=805
SPAN = float(np.median(COLUMNS[RIGHT])-np.median(COLUMNS[LEFT]))

def frames(path,lo,hi):
    vf=f'select=between(n\\,{lo}\\,{hi-1})'
    p=subprocess.Popen(['ffmpeg','-v','error','-i',str(path),'-vf',vf,'-frames:v',str(hi-lo),
                        '-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=subprocess.PIPE)
    try:
        for n in range(lo,hi):
            buf=p.stdout.read(SIZE)
            if len(buf)!=SIZE:raise ValueError(f'short read at {n}')
            yield n,np.frombuffer(buf,np.uint8)
    finally:
        p.stdout.close()
        p.wait()

def luma(frame):return frame[:W*H].reshape(H,W)

def catalog(image):
    profiles=gaussian_filter1d(image[8:175,COLUMNS].T.astype(float),1.2,axis=1)
    centers=np.argmax(-np.gradient(profiles,axis=1)[:,5:-5],axis=1)+5
    at=centers[:,None]+np.arange(-5,6)
    ref=np.take_along_axis(profiles,at,axis=1)
    return at, ref-ref.mean(axis=1,keepdims=True)

def evaluate(y,template):
    top=float(np.median(y[14:30,300:1000]));sky=float(np.median(y[180:240,500:1000]))
    profiles=y[10:230,PUBLIC_COLUMNS].astype(float)-(top+sky)/2
    crossed=(profiles[:-1]>0)&(profiles[1:]<=0)
    x=np.flatnonzero(crossed.any(axis=0));i=np.argmax(crossed[:,x],axis=0)
    yy=i+profiles[i,x]/(profiles[i,x]-profiles[i+1,x])+10
    slope=np.polyfit(PUBLIC_COLUMNS[x]-640.,yy,1)[0]
    at,ref=template
    # Independent, local profile registration, followed by medians over two
    # groups of 50+ columns and a right-minus-left difference.
    pro=gaussian_filter1d(y[8:175,COLUMNS].T.astype(float),1.2,axis=1)
    pro=np.pad(pro,((0,0),(14,14)),mode='edge')
    ix=np.arange(len(pro))[:,None]
    curr=pro[ix,at+8];curr-=curr.mean(axis=1,keepdims=True)
    best=np.full(len(at),np.inf);shift=np.zeros(len(at))
    for k in range(-6,6):
        nxt=pro[ix,at+k+15]
        nxt-=nxt.mean(axis=1,keepdims=True)
        step=nxt-curr
        beta=np.clip(np.sum(step*(ref-curr),axis=1)/(np.sum(step**2,axis=1)+1e-10),0,1)
        cost=np.sum((curr+beta[:,None]*step-ref)**2,axis=1)
        use=cost<best
        shift[use]=k+beta[use];best[use]=cost[use]
        curr=nxt
    return [SPAN*slope,np.median(shift[RIGHT])-np.median(shift[LEFT])]

def translate(frame,dx,dy):
    offsets=(0,W*H,W*H*5//4);out=[]
    for offset,t in zip(offsets,(1,2,2)):
        w,h=W//t,H//t
        a=frame[offset:offset+w*h].reshape(h,w)
        mat=np.array([[1,0,dx/t],[0,1,dy/t]],np.float32)
        out.append(cv2.warpAffine(a,mat,(w,h),borderMode=cv2.BORDER_REPLICATE,flags=cv2.INTER_CUBIC).ravel())
    return np.concatenate(out)

def rigid_controls(src,xy,indices):
    n=len(indices);series={}
    for ref_frame,ref in src.items():
        ir=indices.index(ref_frame)
        templ=catalog(luma(ref));before=[]
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'control.mp4'
            p=subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','24',
                                '-i','-','-c:v','libx264','-preset','veryfast','-profile:v','main','-crf','23',str(path)],stdin=subprocess.PIPE)
            for dx,dy in xy-xy[ir]:
                a=translate(ref,dx,dy)
                p.stdin.write(a.tobytes())
                before.append(evaluate(luma(a),templ))
            p.stdin.close()
            if p.wait():raise RuntimeError('x264')
            after=[evaluate(luma(frame),templ) for _,frame in frames(path,0,n)]
        series[f'still{ref_frame}_raw']=before
        series[f'still{ref_frame}_crf23']=after
    return series

def assess(obs,w,idx):
    data=np.full((240,2),np.nan);data[idx]=obs
    out=[]
    for axis in range(2):
        split={}
        for lo,hi in ((0,120),(120,240)):
            # Keep the filter fully within the observed subinterval (Vimeo opens on frame 32).
            lo=max(lo,idx[0])
            s=np.apply_along_axis(hp,0,w[lo:hi]);y=hp(data[lo:hi,axis])
            ok=np.isfinite(y)&np.all(np.isfinite(s),axis=1)
            y,s=y[ok],s[ok]
            c=np.linalg.lstsq(s,y,rcond=None)[0]
            split['train' if hi==120 else 'test']={'coefficients':c.tolist(),'sd':float(np.std(y)),
                                                  'n':len(y)}
            if hi==120:train=c
            else:
                pred=s@train
                split['test']['frozen_r']=float(np.corrcoef(y,pred)[0,1])
                split['test']['frozen_r2']=float(1-np.mean((y-pred)**2)/np.var(y))
                split['test']['pred_rms']=float(np.std(pred))
                split['test']['resid_rms']=float(np.sqrt(np.mean((y-pred)**2)))
        out.append(split)
    return out

def run(name,path,select,air,w,jac):
    ref_indices=[n for n in (0,40,80,108) if n in select.values()][:3]
    ref_t=min(select.values()) if name=='drone' else 80
    wanted={v for v,n in select.items() if n in [*ref_indices,ref_t]}
    needed={}
    for v,frame in frames(path,min(wanted),max(wanted)+1):
        if v in wanted:needed[select[v]]=frame
    templ=catalog(luma(needed[ref_t]));real=[];idx=[]
    for v,frame in frames(path,min(select),max(select)+1):
        if v not in select:continue
        idx.append(select[v]);real.append(evaluate(luma(frame),templ))
    assert np.all(np.diff(idx)==1)
    xy=np.linalg.solve(jac,np.column_stack([air['wing'][idx],air['nose'][idx]]).T).T
    controls=rigid_controls({i:needed[i] for i in ref_indices},xy,idx)
    results={}
    values={'measured':np.array(real)}
    for key,raw in controls.items():
        # Keep individual controls and the measurements minus the control. The
        # constant reference slope cancels in the filtering and scoring.
        values[key]=np.array(raw)
        values['measured_minus_'+key]=np.array(real)-raw
    for k,a in values.items():results[k]=assess(a,w,idx)
    np.savetxt(HERE/f'Differential{name.title()}.csv',np.column_stack([idx,*values.values()]),delimiter=',',
               header=','.join(['frame']+[f'{k}_{j}' for k in values for j in ('slope','groups')]),comments='')
    return results

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,required=True);ap.add_argument('--vimeo',type=Path)
    a=ap.parse_args();sys.path.insert(0,str(a.project/'tools'))
    from ae_wiggle import wiggle
    w=make_signals(wiggle,np.arange(240),'2014');jac=np.array(json.loads((HERE/'TranslateStill.json').read_text())['jacobian'])[:2]
    result={'span_pixels':SPAN}
    result['drone']=run('drone',a.project/'videos/drone.mp4',{n:n for n in range(240)},table('Drone'),w,jac)
    if a.vimeo is not None:
        vm=table('Vimeo');sync=table('Sync');sel={int(sync['matched_vimeo'][n]):n for n in np.flatnonzero(np.isfinite(vm['wing']))}
        result['vimeo']=run('vimeo',a.vimeo,sel,vm,w,jac)
    (HERE/'WingDifferential.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
