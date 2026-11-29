"""Rerun the complete published quick-search grid on paired Fourier surrogates.

python3 -B search_null.py REPOSITORY [--seeds 10] [--trials 31]

For each surrogate, both measured directions share a random Fourier phase at
each positive frequency. This preserves their auto- and cross-periodograms,
including the sign and magnitude of the odd-even term. The temporal alignment
with the published gradient table is randomized. Every surrogate receives all
property, seed, frequency, rate, part, and bounded start-frame choices in the
specified grid. Each axis may choose a different start and expression.
"""
import argparse
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.fft import irfft, next_fast_len, rfft


N = 240
B = 4096
FPS = [Fraction(24000,1001),Fraction(24),Fraction(25),Fraction(30000,1001),Fraction(30)]
FREQUENCIES = [2, 2.5, 3, 4, 5, 6, 7, 7.5, 8, 9, 10, 11, 12, 12.5, 13, 14, 15, 16, 17, 18, 20, 22, 24, 25, 30]
PROPERTIES = [10,11,5,28,4,12]


def faces(coord):
    v = 65536 + coord
    lo, frac = int(v) % B, v % 1
    w = frac*frac*(3-2*frac)
    return ((lo,1-w,frac),((lo+1)%B,w,frac-1))


def coefficients(gradients, perm, prop, seed, dim):
    a = prop/7.3923+0.17312
    b = dim/2.5271+seed*0.3373+0.47512
    slope, offset = np.zeros(B), np.zeros(B)
    grid = np.arange(B)
    constants = (b,a) if dim == 0 else (a,b)
    for iv,wv,dv in faces(constants[0]):
        for iz,wz,dz in faces(constants[1]):
            x, y = (grid,iv) if dim==0 else (iv,grid)
            g = gradients[(perm[perm[x]+y]+iz)%B]
            slope += wv*wz*g[:,dim]
            offset += wv*wz*(dv*g[:,1-dim]+dz*g[:,2])
    return np.r_[slope,slope[0]]*3, np.r_[offset,offset[0]]*3


def sequence(prop_line,seed,freq,fps,count):
    grid = (np.arange(count)/float(fps)+0.761234)*freq + seed*0.5123
    ix = np.asarray(grid,np.int32)
    frac = grid - ix
    i = ix % B
    slope,offset = prop_line
    a = slope[i]*frac + offset[i]
    b = slope[i+1]*(frac-1) + offset[i+1]
    return a + frac*frac*(3-2*frac)*(b-a)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path)
    ap.add_argument('--seeds',type=int,default=10)
    ap.add_argument('--trials',type=int,default=31)
    args=ap.parse_args()
    sys.path.insert(0,str(args.repo.resolve()/'tools'))
    from ae_wiggle import tables, wiggle
    g,p=tables('2014')
    m = np.genfromtxt(args.repo/'data/measured_shake.csv',names=True,delimiter=',')
    data = np.stack((m['wing_y'],m['nose_x']))
    t = np.arange(N)/N
    trend = np.array([np.ones(N),t,t**2]).T
    data -= (trend @ np.linalg.lstsq(trend,data.T,rcond=None)[0]).T
    data /= data.std(axis=1)[:,None]
    rng = np.random.default_rng(98911)
    ntrials = args.trials+1
    phases = np.exp(1j*rng.uniform(0,2*np.pi,(ntrials,1,N//2+1)))
    phases[:,:,[0,-1]]=1
    phases[0]=1
    surrogates = irfft(rfft(data)[None,:,:]*phases,n=N,axis=2).reshape(-1,N)
    assert np.max(np.abs(surrogates[:2]-data)) < 1e-9
    @lru_cache(maxsize=8)
    def templates(nfft):
        return rfft(surrogates[:,::-1].astype(np.float32),nfft)
    peak = np.zeros(2*ntrials)
    params = [[None]*6 for _ in peak]
    max_error = 0.
    # Loop length-first to reuse the target FFTs. Each convolution exactly covers
    # its original one-traversal window; rounding the FFT length reuses buffers.
    lines = {(prop,seed,dim):coefficients(g,p,prop,seed,dim)
             for prop in PROPERTIES for seed in range(1,args.seeds+1) for dim in (0,1)}
    for f in FREQUENCIES:
        for rate in FPS:
            starts = int(B*rate/Fraction(f))
            n = starts+N-1
            nfft = next_fast_len(n + N-1,real=True)
            kernel = templates(nfft)
            for (prop,seed,dim),line in lines.items():
                wave = sequence(line,seed,f,rate,n)
                if f == 12 and rate==FPS[0]:
                    sample = np.arange(0,len(wave),53)
                    ref = wiggle(sample/float(rate),f,1,prop,seed,dim)
                    max_error = max(max_error,float(np.abs(ref-wave[sample]).max()))
                sums = np.r_[0,np.cumsum(wave)]
                squares = np.r_[0,np.cumsum(wave**2)]
                variance = (squares[N:]-squares[:-N])/N - ((sums[N:]-sums[:-N])/N)**2
                denom = np.asarray(N*np.sqrt(np.maximum(variance,1e-12)),np.float32)
                conv = irfft(rfft(wave.astype(np.float32),nfft)*kernel,nfft)
                corr = np.abs(conv[:,N-1:N-1+starts]/denom)
                idx = corr.argmax(axis=1)
                rs = corr[np.arange(len(peak)),idx]
                better = rs>peak
                for j in np.flatnonzero(better):
                    params[j]=[prop,seed,float(f),str(rate),dim,int(idx[j])]
                peak[better]=rs[better]
        print(f'Finished frequency {f}',file=sys.stderr,flush=True)
    assert max_error<1e-8
    peak = peak.reshape(ntrials,2)
    stats = np.column_stack((peak,peak.min(axis=1)))
    records = []
    for i, v in enumerate(stats):
        records.append({'kind':'observed' if i==0 else 'phase_surrogate', 'trial':i, 
                        'score':v.tolist(),'parameters_wing_nose':params[2*i:2*i+2]})
    out = dict(property_ids=PROPERTIES,seeds=args.seeds,frequencies=FREQUENCIES,
               settings=len(PROPERTIES)*args.seeds*len(FREQUENCIES)*len(FPS),
               parts_per_setting=2, max_wiggle_check_error=max_error,
               statistics=['full_search_max_abs_r_wing','full_search_max_abs_r_nose','minimum_of_those_independent_maxima'],
               null_replicates=args.trials,observed=stats[0].tolist(),
               null_maximum=stats[1:].max(axis=0).tolist(),null_median=np.median(stats[1:],axis=0).tolist(),
               null_at_least_observed=(stats[1:]>=stats[0]).sum(axis=0).tolist(),records=records)
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
