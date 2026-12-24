"""Cycle-by-cycle model of the TPS55340 siren converter: peak current mode, slope compensation, DCM."""
import numpy as np, itertools, sys
from concurrent.futures import ProcessPoolExecutor
F=477e3; T=1/F; RF=100e3; L=4.7e-6; RS=.015
def run(R3,C4,C5,vb,p,v12,en,tend,css=47e-9,Cp=220e-6*.8,Ep=.04,Cc=26e-6,ksl=1.,gap=.29,ib=42e-6,ilim=5.25,Lk=1.,gm=360e-6,v0=None):
    l=L*Lk; vc4=vc=0.; ss=0.; i=0.; pv=(max(vb,v12(0))-.4) if v0 is None else v0; cp=pv; Vth=1.04; lo=Vth-gap; n=int(tend/T); out=np.zeros((n//10,4)); tss=0; ch=0
    Rb=.12
    for k in range(n):
        t=k*T; e=en(t); vin=vb-Rb*i*.5
        if e: ss=min(1.8,ss+6e-6*T/css)
        else: ss=max(0,ss-ss*T/(5e3*css)); 
        fb=pv*49.9/365.9; hi=min(3.1,ss)
        ig=max(-ib,min(ib,gm*(1.229-fb))) if e else 0
        # COMP network: vc is the voltage on C5, C4 sits behind R3
        a=T/(R3*C5)
        if a>.3:
            m=int(a/.3)+1
        else: m=1
        for _ in range(m):
            i3=(vc-vc4)/R3; vc+=(ig-i3)*T/m/C5; vc4+=i3*T/m/C4
        if e:
            vc=min(max(vc,min(lo,hi)),hi)
        else: vc=0; vc4*=.98
        d1=max(.05,min(1,(vin)/(pv+.45))); Se=ksl*(.32/RF/(16*d1*6e-12)+.5e-6/6e-12)
        m1=(vin-i*.08)/l; vd=pv+.42; m2=(vd-vin)/l; dv=vc-Vth
        ts=T*(4 if fb<.9 and ss>1.7 else 1)
        if dv<=0 or not e: ton=0.
        else: ton=min(.89*T,(dv-RS*i)/(RS*m1+Se)); ton=0. if ton<0 else ton
        if ton>0 and i+m1*ton>ilim: ton=max(0,(ilim-i)/m1)
        if 0<ton<75e-9: ton=75e-9
        ip=i+m1*ton; tf=T-ton
        if m2>0:
            tz=ip/m2
            if tz<tf: q=ip*tz/2; i=0.
            else: i2=ip-m2*tf; q=(ip+i2)/2*tf; i=i2
        else: i2=ip-m2*tf; q=(ip+i2)/2*tf; i=min(i2,(vb-.4-pv)/.1 if vb-.4>pv else 0)
        id=q/T; v=v12(t)-.38
        il=p(t)/max(pv,4.4) if pv>4.2 else 0
        g=T/Cc; num=pv+g*(id-il+cp/Ep); den=1+g/Ep; pn=num/den
        if v>pn: pn=(num+g*v/.05)/(den+g/.05)
        pv=pn; cp+=(pv-cp)/Ep*T/Cp
        ch=max(ch,ip)
        if k%10==0 and k//10<len(out): out[k//10]=(t,pv,ip,vc)
    return out
z=lambda t:0.
ON=lambda t:t>1e-3
def cases(a):
    R3,C4,C5,ksl,gap,ib,vb,il=a[:8]; r={}
    kw=dict(ksl=ksl,gap=gap,ib=ib,ilim=il)
    if len(a)>8: kw['Cp']=a[8]*.8; kw['Ep']=.04*220e-6/a[8]
    o=run(R3,C4,C5,vb,z,z,ON,.05,**kw); r['start_max']=o[:,1].max()
    o=run(R3,C4,C5,vb,lambda t:.2 if t<.03 or t>.05 else 6.,z,ON,.07,**kw); m=o[:,0]>.028; r['load_min']=o[m,1].min(); r['release_max']=o[m,1].max(); w=(o[:,0]>.045)&(o[:,0]<.0499); r['load_avg']=o[w,1].mean(); r['ripple']=np.ptp(o[w,1])
    o=run(R3,C4,C5,vb,lambda t:6.,lambda t:12. if t<.03 else 0.,ON,.05,v0=11.6,**kw); m=o[:,0]>.028; r['cut_min']=o[m,1].min(); w=o[:,0]>.045; r['cut_avg']=o[w,1].mean()
    return r
COR=[(ksl,gap,ib,vb,il) for ksl in(.7,1.3) for gap,ib in((.2,55e-6),(.38,30e-6)) for vb,il in((4.0,5.25),(5.4,7.75))]
if __name__=='__main__':
    from comp import loop,C
    CAND=[(1300,470e-9,10e-9),(1300,100e-9,10e-9),(1800,68e-9,6.8e-9),(2000,47e-9,4.7e-9),(2000,100e-9,4.7e-9),(3300,47e-9,3.3e-9)]
    jobs=[(c,(*c,k,g,ib,vb,il)) for c in CAND for k,g,ib,vb,il in COR]
    with ProcessPoolExecutor(8) as ex: R=list(ex.map(cases,[j[1] for j in jobs]))
    for c in CAND:
        rr=[x for x,j in zip(R,jobs) if j[0]==c]; q=[loop(x[0],9.0,x[1],x[2],x[3],x[4],*c,x[5],x[6]) for x in C]
        print(f'R157 {c[0]} C210 {c[1]*1e9:.0f}n C211 {c[2]*1e9:.1f}n | phase margin {min(x[1] for x in q):.0f}° gain margin {min(x[2] for x in q):.0f} dB fc {min(x[0] for x in q):.0f}-{max(x[0] for x in q):.0f} | start-up ≤{max(x["start_max"] for x in rr):.1f} V, 6 W load ≥{min(x["load_min"] for x in rr):.2f} V, load release ≤{max(x["release_max"] for x in rr):.1f} V, battery cut ≥{min(x["cut_min"] for x in rr):.2f} V, 6 W avg {min(x["load_avg"] for x in rr):.2f}, ripple {max(x["ripple"] for x in rr)*1e3:.0f} mV',flush=True)
