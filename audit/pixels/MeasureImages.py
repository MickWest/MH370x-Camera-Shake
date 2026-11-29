"""Measure image motion without importing the wiggle or consulting its predictions.

Run with Python 3, numpy, OpenCV and scipy. Both movies are 1280x720. For Vimeo
the local source path can be replaced via --vimeo. Outputs are written next to this file.
"""
from pathlib import Path
import argparse
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parent
cv2.setNumThreads(1)
WING = np.arange(185,1100,6)  # no column on the published 200+8*k grid
NOSE = np.arange(291,640,6)    # no row on the published 300+8*k grid

def source_frames(path,start,end):
    video=cv2.VideoCapture(str(path))
    if not video.isOpened(): raise IOError(path)
    if start: video.set(cv2.CAP_PROP_POS_FRAMES,start)
    for n in range(start,end):
        ok,frame=video.read()
        if not ok: raise EOFError(n)
        yield n,frame
    video.release()

def outlines(image):
    green=image[:,:,1]
    return (green[8:175,WING].T.astype(float),green[NOSE,163:480].astype(float))

class EdgeRegister:
    """Find the whole edge's displacement against the first frame, separately in each scan line."""
    def __init__(self,image):
        self.edges=[]
        for profiles in outlines(image):
            profiles=gaussian_filter1d(profiles,1.2,axis=1)
            center=np.argmax(-np.gradient(profiles,axis=1)[:,5:-5],axis=1)+5
            at=center[:,None]+np.arange(-5,6)
            ref=np.take_along_axis(profiles,at,axis=1)
            # A steep edge is required in the reference only (no model or later frames used).
            valid=(ref[:,0]-ref[:,-1])>45
            print('reference valid',int(valid.sum()),'of',len(valid),flush=True)
            self.edges.append((at,ref,valid))
    def evaluate(self,image):
        result=[]
        for profiles,(at,ref,valid) in zip(outlines(image),self.edges):
            profiles=gaussian_filter1d(profiles,1.2,axis=1)
            # After mean subtraction, get the subpixel displacement minimizing profile mismatch.
            # For each integer shift, infer the best fractional shift by linear interpolation.
            profiles=np.pad(profiles,((0,0),(24,24)),mode='edge')
            ref=ref-ref.mean(axis=1)[:,None]
            xy=np.arange(len(profiles))[:,None]
            diffs=profiles[xy,at+12]-profiles[xy,at+12].mean(axis=1)[:,None]
            best=np.full(len(at),np.inf); shift=np.full(len(at),np.nan)
            for k in range(-12,12):
                nxt=profiles[xy,at+25+k]
                nxt-=nxt.mean(axis=1)[:,None]
                step=nxt-diffs
                beta=np.clip(np.sum(step*(ref-diffs),axis=1)/(np.sum(step*step,axis=1)+1e-9),0.,1.)
                cost=np.mean((diffs+beta[:,None]*step-ref)**2,axis=1)
                update=cost<best
                shift[update]=k+beta[update]; best[update]=cost[update]
                diffs=nxt
            parts=(valid,) if len(at)==len(WING) else (valid,valid&(NOSE<=510),valid&(NOSE>=561))
            result.extend(np.median(shift[v]) if v.any() else np.nan for v in parts)
        return result

def cloud_image(image):
    # Blue has contrast in the blue-colored cloud field. Blur suppresses small grain,
    # then use a constant gain to recover 8-bit optical flow precision in the dark sky.
    return np.clip(cv2.GaussianBlur(image[:,:,0],(0,0),2).astype(float)*1.7,0,255).astype('uint8')

def cloud_pair(prev,cur):
    # Fixed grid outside the nose and wing throughout the discovery clip.
    # Redetect spatial features from the earlier of each pair. Equal vote per tile.
    disps=[]
    for y0 in (205,360,515):
        for x0 in (370,550,730,910):
            tile=prev[y0:y0+136,x0:x0+160]
            pts=cv2.goodFeaturesToTrack(tile,maxCorners=18,qualityLevel=.015,minDistance=11,blockSize=9)
            if pts is None: continue
            pts+=np.array([x0,y0],np.float32)
            disps.append(pts)
    if len(disps)==0:return [np.nan]*4
    allpts=np.concatenate(disps)
    lk=dict(winSize=(41,41),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,25,.01),minEigThreshold=0.00003)
    loc,st,_=cv2.calcOpticalFlowPyrLK(prev,cur,allpts,None,**lk)
    back,st2,_=cv2.calcOpticalFlowPyrLK(cur,prev,loc,None,**lk)
    good=(st[:,0]>0)&(st2[:,0]>0)&(np.linalg.norm((back-allpts)[:,0],axis=1)<.6)
    motion=(loc-allpts)[:,0]
    tiles=[];start=0
    for pts in disps:
        stop=start+len(pts);rows=motion[start:stop][good[start:stop]]
        if len(rows)>=4:tiles.append(np.median(rows,axis=0))
        start=stop
    shift=np.median(tiles,axis=0) if len(tiles)>=3 else (np.nan,np.nan)
    return [*shift,len(tiles),good.sum()]

def signature(frame):
    # Timing signature for the new encoding. Only texture of lower-right clouds
    # enters; neither of the edges used for airframe registration enters.
    a=cv2.resize(frame[405:690,715:1095,0],(57,43),interpolation=cv2.INTER_AREA).astype(np.float32)
    sig=(a-cv2.GaussianBlur(a,(0,0),1.1)).flatten()
    sig-=sig.mean();return sig/(np.linalg.norm(sig)+1e-6)

def tile_displacement(prev,cur):
    # The fixed lower-right grid contains cloud texture in the original interval.
    # Blur before decimation separates coarse structure from fine, changing grain.
    # Per-tile normalized template match of a 96x96-pixel core over +/-40 px.
    shifts=[];quality=[]
    for y in (240,400,560):
        for x in (420,600,780,960):
            i,j=y//2,x//2
            a=prev[i-24:i+24,j-24:j+24]
            b=cur[i-44:i+44,j-44:j+44]
            if np.std(a)<1:continue
            grid=cv2.matchTemplate(b,a,cv2.TM_CCOEFF_NORMED)
            _,v,_,(cx,cy)=cv2.minMaxLoc(grid)
            if min(cx,cy,40-cx,40-cy)<1 or v<.65:continue
            center=grid[cy,cx]
            sub=[]
            for l,r in ((grid[cy,cx-1],grid[cy,cx+1]),(grid[cy-1,cx],grid[cy+1,cx])):
                sub.append(float(np.clip(.5*(l-r)/min(-1e-9,float(l-2*center+r)),-.75,.75)))
            shifts.append(2*(np.array([cx,cy])+sub-20));quality.append(v)
    if not shifts:return [np.nan,np.nan,0,np.nan]
    med=np.median(shifts,axis=0)
    return [*med,len(shifts),np.median(quality)]

def coarse_image(im,sigma):
    blue=im[:,:,0].astype(np.float32)
    return cv2.GaussianBlur(blue,(0,0),sigma)[::2,::2].copy()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--drone',type=Path,required=True)
    parser.add_argument('--vimeo',type=Path)
    parser.add_argument('--end',type=int,default=961)
    args=parser.parse_args()
    rows=[];signatures=[];prev=None;previous=None;tiles=[]
    for f,im in source_frames(args.drone,0,args.end):
        if f==0:
            reg=EdgeRegister(im)
            synthetic=[]
            for dx,dy in [(0,0),(.75,0),(0,1.25),(-1.4,.65),(1.7,-1.3)]:
                mat=np.float32([[1,0,dx],[0,1,dy]])
                test=cv2.warpAffine(im,mat,(1280,720),flags=cv2.INTER_CUBIC)
                synthetic.append([dx,dy,*reg.evaluate(test)])
            np.savetxt(ROOT/'Synthetic.csv',synthetic,delimiter=',',header='dx,dy,wing,nose,nose_upper,nose_lower',comments='')
        edges=reg.evaluate(im) if f<241 else [np.nan]*4
        if f<240: signatures.append(signature(im))
        images=[coarse_image(im,s) for s in (4,9)]
        tiles.append([f,*([np.nan]*8 if previous is None else
                           tile_displacement(previous[0],images[0])+tile_displacement(previous[1],images[1]))])
        previous=images
        cur=cloud_image(im)
        cloud=[np.nan]*4 if prev is None else cloud_pair(prev,cur)
        rows.append([f,*edges,*cloud])
        prev=cur
    np.savetxt(ROOT/'Drone.csv',rows,delimiter=',',header='frame,wing,nose,nose_upper,nose_lower,cloud_dx,cloud_dy,tiles,features',comments='')
    np.savetxt(ROOT/'CloudTiles.csv',tiles,delimiter=',',header='frame,dx4,dy4,n4,quality4,dx9,dy9,n9,quality9',comments='')
    if args.vimeo is not None:
        measure_vimeo(args.vimeo,signatures)

def measure_vimeo(vimeo,signatures):
    # Wide window anchored by the case's prior, independently calibrated movie timing.
    # Verify every match locally from cloud texture with no wiggle or edge query.
    base=2300
    batch=[]
    # First pass stores only signatures.
    for v,im in source_frames(vimeo,base,2640):
        batch.append(signature(im))
    rows=[];scores=np.array(signatures)@np.array(batch).T
    for f,row in enumerate(scores):
        expected=round((f+1866.276)/.8008)
        inds=np.arange(expected-4,expected+5)
        winner=inds[np.argmax(row[inds-base])]
        rows.append([f,expected,winner,row[winner-base],max(row[inds[(np.abs(inds-winner)>1)]-base])])
    r=np.array(rows); select={}
    # The compilation fades up from another shot. A low or ambiguous match
    # cannot establish a frame correspondence and cannot serve as a template.
    for i,v in enumerate(r[:,2].astype(int)):
        monotone=(i==0 or v>r[i-1,2]) and (i==len(r)-1 or v<r[i+1,2])
        if monotone and abs(v-r[i,1])<=1 and r[i,3]>=.60 and r[i,3]-r[i,4]>=.025:
            select.setdefault(v,[]).append(i)
    np.savetxt(ROOT/'Sync.csv',r,delimiter=',',header='frame,predicted_vimeo,matched_vimeo,cloud_ncc,other_ncc_outside_one',comments='')
    motion=np.full((240,5),np.nan)
    ref=int(r[80,2]);assert ref in select
    _,refim=next(source_frames(vimeo,ref,ref+1))
    reg=EdgeRegister(refim)
    for v,im in source_frames(vimeo,base,2640):
        if v not in select:continue
        for f in select[v]:
            motion[f]=[f,*reg.evaluate(im)]
    np.savetxt(ROOT/'Vimeo.csv',motion,delimiter=',',header='frame,wing,nose,nose_upper,nose_lower',comments='')

if __name__=='__main__':main()
