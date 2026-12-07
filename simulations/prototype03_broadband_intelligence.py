#!/usr/bin/env python3
"""Prototype 03: multi-frequency acoustic control, array placement and online EWLS."""
import argparse, csv
from dataclasses import dataclass
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

@dataclass(frozen=True)
class Room:
    dims: tuple = (8.0, 6.0, 3.5)
    reflection: float = 0.72
    order: int = 1
    c: float = 343.0

@dataclass(frozen=True)
class Setup:
    desired: tuple = (1.0, 4.75, 1.2)
    interferer_a: tuple = (1.0, 1.0, 1.2)
    interferer_b: tuple = (1.0, 2.45, 1.2)
    suppression: tuple = (6.3, 2.1, 1.2)
    target: tuple = (6.3, 4.65, 1.2)

def grid(center, width, height, nx, ny):
    cx,cy,cz=center
    x,y=np.meshgrid(np.linspace(cx-width/2,cx+width/2,nx),np.linspace(cy-height/2,cy+height/2,ny))
    return np.column_stack((x.ravel(),y.ravel(),np.full(x.size,cz)))

def images(src, room):
    Lx,Ly,Lz=room.dims; idx=range(-room.order,room.order+1); pts=[]; weights=[]
    for ix in idx:
      for iy in idx:
       for iz in idx:
        pts.append((2*ix*Lx+(-1)**ix*src[0],2*iy*Ly+(-1)**iy*src[1],2*iz*Lz+(-1)**iz*src[2]))
        weights.append(room.reflection**(abs(ix)+abs(iy)+abs(iz)))
    return np.asarray(pts),np.asarray(weights)

def transfer(src, rec, f, room, cache):
    key=(tuple(np.round(src,6)),float(f))
    if key not in cache: cache[key]=images(src,room)
    img,w=cache[key]; k=2*np.pi*f/room.c
    r=np.maximum(np.linalg.norm(rec[:,None,:]-img[None,:,:],axis=2),0.08)
    return np.sum(w[None,:]*np.exp(-1j*k*r)/r,axis=1)

def matrix(srcs, rec, f, room, cache):
    return np.column_stack([transfer(s,rec,f,room,cache) for s in srcs])

def interferers(rec,f,room,setup,cache):
    a=transfer(np.asarray(setup.interferer_a),rec,f,room,cache)
    b=transfer(np.asarray(setup.interferer_b),rec,f,room,cache)
    return a+0.62*np.exp(1j*0.55)*b

def db(a,b): return float(20*np.log10(max(a,1e-12)/max(b,1e-12)))
def rms(x): return float(np.sqrt(np.mean(np.abs(x)**2)))

def choose(cands,sup,tgt,design_f,room,nsel):
    cache={}; feats=[]; penalties=[]
    for f in design_f:
        gs=matrix(cands,sup,f,room,cache); gt=matrix(cands,tgt,f,room,cache)
        feats.append(gs); penalties.append(np.sum(abs(gt)**2,axis=0)/(np.sum(abs(gs)**2,axis=0)+1e-12))
    F=np.concatenate(feats,axis=0); F=F/(np.sqrt(np.sum(abs(F)**2,axis=0))[None,:]+1e-12)
    pen=np.mean(np.vstack(penalties),axis=0); chosen=[]
    for _ in range(nsel):
        best,bscore=None,-np.inf
        for i in range(len(cands)):
            if i in chosen: continue
            if chosen and min(np.linalg.norm(cands[i]-cands[j]) for j in chosen)<0.42: continue
            ids=chosen+[i]; gram=F[:,ids].conj().T@F[:,ids]
            sign,ld=np.linalg.slogdet(np.eye(len(ids))+7*gram)
            score=(ld if sign>0 else -1e9)-1.25*np.sum(pen[ids])
            if score>bscore: best,bscore=i,score
        if best is None: break
        chosen.append(best)
    return chosen

def drive(gs,gt,pi,beta,effort=0.02):
    n=gs.shape[1]; h=gs.conj().T@gs+beta*(gt.conj().T@gt)+effort*np.eye(n)
    return np.linalg.solve(h,-gs.conj().T@pi)

def ewls(g,rng,drift=None,n=260,forget=0.985,noise_ratio=0.001):
    nm,ns=g.shape; rxx=1e-3*np.eye(ns,dtype=complex); ryx=np.zeros((nm,ns),complex)
    scale=max(rms(g),1e-9)
    if drift is None: drift=(1+rng.normal(0,.03,ns))*np.exp(1j*np.deg2rad(rng.normal(0,2,ns)))
    gd=g*drift[None,:]; split=n//2; pre=np.nan
    for k in range(n):
        plant=g if k<split else gd
        x=(rng.standard_normal(ns)+1j*rng.standard_normal(ns))/np.sqrt(2*ns)
        noise=noise_ratio*scale*(rng.standard_normal(nm)+1j*rng.standard_normal(nm))/np.sqrt(2)
        y=plant@x+noise
        rxx=forget*rxx+np.outer(x,x.conj()); ryx=forget*ryx+np.outer(y,x.conj())
        if k==split-1:
            gp=np.linalg.solve(rxx.T,ryx.T).T; pre=np.linalg.norm(gp-g)/(np.linalg.norm(g)+1e-12)
    gh=np.linalg.solve(rxx.T,ryx.T).T; post=np.linalg.norm(gh-gd)/(np.linalg.norm(gd)+1e-12)
    return gh,gd,float(pre),float(post),drift

def refine(cands,initial,design_f,room,setup,beta=.75,rounds=4):
    sup=grid(setup.suppression,1.2,.9,4,3); tgt=grid(setup.target,1,.8,4,3); cache={}; pre=[]
    for f in design_f:
        pre.append((matrix(cands,sup,f,room,cache),matrix(cands,tgt,f,room,cache),
                    interferers(sup,f,room,setup,cache),transfer(np.asarray(setup.desired),tgt,f,room,cache)))
    def score(ids):
        vals=[]
        for ga,gt,pi,pd in pre:
            gs,gtt=ga[:,ids],gt[:,ids]; u=drive(gs,gtt,pi,beta)
            red=db(rms(pi),rms(pi+gs@u)); leak=db(rms(gtt@u),rms(pd))
            vals.append(red-.7*max(0,leak+12))
        return float(np.mean(vals))
    selected=list(dict.fromkeys(int(np.argmin(np.linalg.norm(cands-p,axis=1))) for p in initial)); cur=score(selected)
    for _ in range(rounds):
        bestscore,bestset=cur,selected
        avail=[i for i in range(len(cands)) if i not in selected]
        for old in selected:
            for new in avail:
                trial=[new if i==old else i for i in selected]; pts=cands[trial]
                d=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2)+np.eye(len(pts))*100
                if d.min()<.38: continue
                sc=score(trial)
                if sc>bestscore+1e-5: bestscore,bestset=sc,trial
        if bestset==selected: break
        selected,cur=bestset,bestscore
    return selected,cur

def evaluate(srcs,frequencies,room,setup,rng,beta0=.75):
    sc=grid(setup.suppression,1.2,.9,4,3); tc=grid(setup.target,1,.8,4,3)
    se=grid(setup.suppression,1.2,.9,11,9); te=grid(setup.target,1,.8,11,9); rows=[]
    for f in frequencies:
        cache={}; gs0=matrix(srcs,sc,f,room,cache); gt0=matrix(srcs,tc,f,room,cache)
        gsh,gsa,spre,spost,drift=ewls(gs0,rng); gth,gta,tpre,tpost,_=ewls(gt0,rng,drift=drift)
        pi=interferers(sc,f,room,setup,cache); pie=interferers(se,f,room,setup,cache)
        gse=matrix(srcs,se,f,room,cache)*drift[None,:]; gte=matrix(srcs,te,f,room,cache)*drift[None,:]
        pd=transfer(np.asarray(setup.desired),te,f,room,cache)
        u0=drive(gsh,gth,pi,0.0); beta=beta0*(1+0.35*np.log2(max(float(f),125)/125))
        u1=drive(gsh,gth,pi,beta)
        before=rms(pie); desired=rms(pd)
        rows.append({"frequency_hz":float(f),"conventional_anc_reduction_db":db(before,rms(pie+gse@u0)),
          "target_preserving_reduction_db":db(before,rms(pie+gse@u1)),
          "conventional_target_control_over_desired_db":db(rms(gte@u0),desired),
          "proposed_target_control_over_desired_db":db(rms(gte@u1),desired),
          "suppression_path_error_before_drift_pct":100*spre,"suppression_path_error_after_drift_pct":100*spost,
          "target_path_error_before_drift_pct":100*tpre,"target_path_error_after_drift_pct":100*tpost,"target_weight":float(beta)})
    return rows

def uniform(cands,n): return cands[np.unique(np.linspace(0,len(cands)-1,n).round().astype(int))]
def write(rows,path):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def plot(opt,uni,chosen,cands,out):
    f=np.array([r['frequency_hz'] for r in opt]); fig,ax=plt.subplots(1,3,figsize=(17,5.2))
    ax[0].semilogx(f,[r['conventional_anc_reduction_db'] for r in opt],'-o',label='Conventional ANC — optimized array')
    ax[0].semilogx(f,[r['target_preserving_reduction_db'] for r in opt],'-s',label='Target-preserving — optimized array')
    ax[0].semilogx(f,[r['target_preserving_reduction_db'] for r in uni],'-^',label='Target-preserving — uniform array')
    ax[0].set(title='Interference reduction by frequency',xlabel='Frequency (Hz)',ylabel='Reduction (dB)'); ax[0].grid(True,which='both',alpha=.3); ax[0].legend(fontsize=7)
    ax[1].semilogx(f,[r['conventional_target_control_over_desired_db'] for r in opt],'-o',label='Conventional ANC')
    ax[1].semilogx(f,[r['proposed_target_control_over_desired_db'] for r in opt],'-s',label='Target-preserving control')
    ax[1].set(title='Control leakage into target zone',xlabel='Frequency (Hz)',ylabel='Control / desired field (dB)'); ax[1].grid(True,which='both',alpha=.3); ax[1].legend(fontsize=8)
    ax[2].scatter(cands[:,1],cands[:,2],s=50,label='Candidate locations'); ax[2].scatter(chosen[:,1],chosen[:,2],s=65,marker='s',label='Optimized array')
    ax[2].set(title='Optimized array geometry (x = 4.2 m)',xlabel='Room y (m)',ylabel='Height z (m)'); ax[2].grid(True,alpha=.3); ax[2].legend(fontsize=8)
    fig.suptitle('Prototype 03 — Broadband acoustic wavefront intelligence'); fig.tight_layout(); out.parent.mkdir(parents=True,exist_ok=True); fig.savefig(out,dpi=180,bbox_inches='tight'); plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parents[1]/'results'); p.add_argument('--reflection-order',type=int,default=1); p.add_argument('--sources',type=int,default=12); a=p.parse_args()
    if not 4<=a.sources<=20: p.error('--sources must be 4–20')
    room,setup=Room(order=a.reflection_order),Setup(); sup=grid(setup.suppression,1.2,.9,4,3); tgt=grid(setup.target,1,.8,4,3)
    cands=np.array([(4.2,y,z) for y in np.linspace(.65,3.85,7) for z in np.linspace(.55,2.95,5)])
    df=np.array([125,250,500,1000,1500,2000],float); seed=np.random.default_rng(20261208)
    greedy=cands[choose(cands,sup,tgt,df,room,a.sources)]; ids,score=refine(cands,greedy,df,room,setup); chosen=cands[ids]; uni=uniform(cands,a.sources)
    freqs=np.geomspace(125,2000,14)
    opt=evaluate(chosen,freqs,room,setup,np.random.default_rng(20261209)); baseline=evaluate(uni,freqs,room,setup,np.random.default_rng(20261209))
    a.output_dir.mkdir(parents=True,exist_ok=True); write(opt,a.output_dir/'prototype03_optimized_array.csv'); write(baseline,a.output_dir/'prototype03_uniform_array.csv')
    with (a.output_dir/'prototype03_array_selection.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['selection_step','candidate_index','x_m','y_m','z_m','final_objective'])
        for i,idx in enumerate(ids): w.writerow([i+1,idx,*chosen[i],score])
    plot(opt,baseline,chosen,cands,a.output_dir/'prototype03_broadband_benchmark.png')
    med=lambda rows,key,lo,hi: float(np.median([r[key] for r in rows if lo<=r['frequency_hz']<=hi]))
    print('Prototype 03 — Broadband acoustic wavefront intelligence'); print(f'Selected {len(chosen)} sources from {len(cands)} candidates; placement objective {score:.2f}')
    print(f"Conventional ANC median reduction, 125–500 Hz: {med(opt,'conventional_anc_reduction_db',125,500):.2f} dB")
    print(f"Target-preserving median reduction, 125–500 Hz: {med(opt,'target_preserving_reduction_db',125,500):.2f} dB")
    print(f"Target-preserving median reduction, 500–2000 Hz: {med(opt,'target_preserving_reduction_db',500,2000):.2f} dB")
    print(f"Median conventional target leakage, 125–2000 Hz: {med(opt,'conventional_target_control_over_desired_db',125,2000):.2f} dB")
    print(f"Median proposed target leakage, 125–2000 Hz: {med(opt,'proposed_target_control_over_desired_db',125,2000):.2f} dB")
    print(f"Median transfer error before drift: {np.median([r['suppression_path_error_before_drift_pct'] for r in opt]):.3f}%")
    print(f"Median transfer error after drift tracking: {np.median([r['suppression_path_error_after_drift_pct'] for r in opt]):.3f}%")
    print(f"Optimized vs uniform full-band median: {med(opt,'target_preserving_reduction_db',125,2000):.2f} vs {med(baseline,'target_preserving_reduction_db',125,2000):.2f} dB")
    print('Simulation only; not physical measurements or real-time broadband ANC.')

if __name__=='__main__': main()
