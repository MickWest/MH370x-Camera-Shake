"""Scan scalar property numbers, including effect-slot IDs, at the fixed candidate phases.

python3 -B property_scan.py REPOSITORY [--max-effects 256]
This locates alternative scalar expression properties in the published numerical
mapping. An effect's property count depends on the plug-in. A numerically possible
parameter beyond the first is not guaranteed to exist on a particular effect.
"""
import argparse
import json
from pathlib import Path
import sys
import numpy as np


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path)
    ap.add_argument('--max-effects',type=int,default=256)
    args=ap.parse_args()
    sys.path.insert(0,str(args.repo.resolve()/'tools'))
    from ae_wiggle import noise3,wiggle
    m=np.genfromtxt(args.repo/'data/measured_shake.csv',names=True,delimiter=',')
    t=np.arange(240)
    poly=np.stack([np.ones(240),t/240,(t/240)**2],axis=1)
    raw=np.stack([m['wing_y'],m['nose_x']],axis=1)
    data=raw-poly@np.linalg.lstsq(poly,raw,rcond=None)[0]
    data/=data.std(axis=0)
    slots=np.arange(args.max_effects)
    # The first parameter is a physically realizable scalar e.g. a Slider Control's Slider.
    # Up to 32 parameter numbers are additionally scanned as hypotheses, not identified controls.
    props=np.r_[np.arange(32),(639 + 128*slots[:,None]+np.arange(1,33)[None,:]).ravel(),30289,30290]
    records=[]
    for i,(freq,seed) in enumerate([(12,1),(13,2)]):
        good=wiggle((t+36)/(24000/1001),freq,1,10+i,seed)
        rows=[]
        for group in np.array_split(props,max(1,len(props)//100)):
            a=group[:,None]/7.3923 +.17312
            b=seed*.3373+.47512
            c=freq*((t[None,:]+36)/(24000/1001)+.761234)+seed*.5123
            waves=noise3(c,b,a)
            peaks=(waves@data[:,i])/(240*waves.std(axis=1))
            centered=(waves-waves.mean(axis=1,keepdims=True))/waves.std(axis=1,keepdims=True)
            cc=np.mean(centered*((good-good.mean())/good.std()),axis=1)
            for prop,pr,cr in zip(group,peaks,cc):
                rows.append(dict(prop=int(prop),abs_observed_r=abs(float(pr)),signed_vs_original=float(cr)))
        ranked=sorted(rows,key=lambda row:-row['abs_observed_r'])
        def high(effects,sliders):
            candidates=[r for r in ranked if 640<=r['prop']<(640+128*effects)
                        and (r['prop']-640)%128 < 32 and (not sliders or (r['prop']-640)%128==0)]
            return candidates[:3]
        records.append(dict(axis=i,nominal=next(r for r in rows if r['prop']==10+i),
                            distant_periodic_number=next(r for r in rows if r['prop']==30289+i),
                            within_32_slots_slider_only=high(32,True),all_slots_slider_only=high(args.max_effects,True),
                            within_32_slots_any_of_first_32=high(32,False),
                            all_slots_any_of_first_32=high(args.max_effects,False)))
    print(json.dumps(records, indent=2))


if __name__=='__main__':
    main()
