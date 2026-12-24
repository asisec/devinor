from simlib import *
B1=block(' '.join([rng('C',1,11),rng('D',1,5),'F1',rng('Q',1,3),rng('R',1,14),'U1','C19',rng('C',20,24)]))
G='n_vbat_prot'; O='n_vbat_sw'
src=lambda w,r=0.05,l='2u': f"Vb s0 0 {w}\nRb s0 s1 {r}\nLb s1 n_bat_in {l}\n"
V=['v(n_bat_in)','v(%s)'%G,'v(%s)'%O,'v(n_q1_g)','v(n_ov_ref)','v(n_ov_b)','i(Vb)','@mq1[id]']
def J(n,body,tran,ov=None,**k): job(n,(block(' '.join([rng('C',1,11),rng('D',1,5),'F1',rng('Q',1,3),rng('R',1,14),'U1','C19',rng('C',20,24)]),ov) if ov else B1)+'\n'+body,tran,[v for v in V if v!='@mq1[id]'],**k)
CP=lambda p,t0: f'Bld {O} 0 I = time>{t0} ? (v({O})>33 ? {p}/v({O}) : (v({O})>30 ? {p}/33*(v({O})-30)/3 : 0)) : 0'
J('p1_ramp',src('PWL(0 0 20m 60 .3 60 1.3 110 1.35 110 2.35 60 2.6 60)')+f"Rl {O} 0 2k",'100u 2.6 0 200u')
J('p1_plug84',src('PWL(0 0 1u 84)',0.03,'1u')+f"Rl {O} 0 10k",'2u 60m 0 5u')
J('p1_surge',src('PWL(0 0 10m 84 .9 84 .90001 150 1 150 1.00001 84 2 84)',0.5)+CP(150,.6),'50u 2 0 100u')
J('p1_rev',src('PWL(0 0 1u -88)')+f"Rl {O} 0 100",'2u 20m 0 10u')
J('p1_low36',src('PWL(0 0 10m 36)')+f"{CP(8,0)}\nIl2 {O} 0 PWL(0 0 1 0 1.001 3)",'50u 1.3 0 100u')
J('p1_short',src('PWL(0 0 5m 84)',0.03,'1u')+f"Vsc g1 0 PWL(0 0 50m 0 50.001m 1)\nSsc {O} 0 g1 0 SSC\n.model SSC SW (vt=0.5 vh=0.1 ron=0.02 roff=100meg)",'2u 52m 0 2u')
import random; random.seed(7)
MC=40
for i in range(MC):
    g=lambda s: max(-1,min(1,random.gauss(0,.4)))*s
    ov={'R5':1e6*(1+g(.0035)),'R6':1e6*(1+g(.0035)),'R9':39e3*(1+g(.0035)),'R7':2.2e6*(1+g(.02)),'R8':2.2e6*(1+g(.02)),'U1':2.5*(1+g(.0185))}
    J(f'p1_mc{i}',src('PWL(0 0 5m 82 .3 82 .8 102 .82 102 1.32 82)')+f"Rl {O} 0 2k",'100u 1.32 0 200u',ov)
go(to=100)
CPL=0
r=R('p1_ramp'); toff=r.cross('v(n_q1_g)',0,60e-3); 
def trip(r,a,top):
    d=r['v(%s)'%G]-r['v(n_ov_b)']; i=np.where((r.t>a)&(r.t<top)&(d>0.5))[0]; j=np.where((r.t>top)&(d<0.3))[0]
    return (r['v(%s)'%G][i[0]] if len(i) else None, r['v(%s)'%G][j[0]] if len(j) else None)
a,b=trip(r,.25,1.32); rep('P1 95 V cutoff','Slowly rising battery voltage',85<a<98 and b and 85<b<a,f'cut off at {a:.1f} V, reconnected at {b:.1f} V; output max {r.mx("v(%s)"%O):.1f} V')
T=[trip(R(f'p1_mc{i}'),.25,.81) for i in range(MC)]; x=[t[0] for t in T if t[0]]; y=[t[1] for t in T if t[1]]
rep('P1 95 V cutoff',f'{MC} boards, part tolerances',len(x)==MC and len(y)==MC and max(x)<100 and min(x)>88.8,f'cutoff {min(x):.1f}–{max(x):.1f} V, reconnect {min(y):.1f}–{max(y):.1f} V')
r=R('p1_plug84'); i=-r['i(Vb)']; e=r.integ(np.clip((r['v(%s)'%G]-r['v(%s)'%O]),0,None)*np.clip(i,0,None)); late=r.t>200e-6
rep('P1 95 V cutoff','Hot-plug to an 84 V battery',i[late].max()<5 and r.at('v(%s)'%O,55e-3)>82,f'output {r.at("v(%s)"%O,55e-3):.1f} V; charging current max {i[late].max():.2f} A, plug-in peak {i.max():.0f} A, Q1 energy {e*1e3:.0f} mJ, |Vgs| max {np.abs(r["v(%s)"%G]-r["v(n_q1_g)"]).max():.1f} V')
r=R('p1_surge'); rep('P1 95 V cutoff','150 V, 100 ms surge (2 A load)',r.mx('v(%s)'%O)<100 and r.at('v(%s)'%O,1.95)>75,f'output max {r.mx("v(%s)"%O):.1f} V, input {r.mx("v(%s)"%G):.0f} V; after the surge {r.at("v(%s)"%O,1.95):.1f} V, Q1 voltage max {(r["v(%s)"%G]-r["v(%s)"%O]).max():.0f} V')
r=R('p1_rev'); rep('P1 95 V cutoff','Reversed battery (-88 V)',r.mn('v(%s)'%O)>-1 and np.abs(r['i(Vb)'][r.t>1e-3]).max()<.01,f'output {r.mn("v(%s)"%O):.2f} V, current {np.abs(r["i(Vb)"][r.t>1e-3]).max()*1e6:.0f} uA')
r=R('p1_low36'); rep('P1 95 V cutoff','36 V battery, 3 A load',36-r.at('v(%s)'%O,1.25)<2.5,f'output {r.at("v(%s)"%O,1.25):.2f} V; Q1 |Vgs| {r.at("v(%s)"%G,1.25)-r.at("v(n_q1_g)",1.25):.1f} V, Q1 loss {(r.at("v(%s)"%G,1.25)-r.at("v(%s)"%O,1.25))*3:.2f} W')
r=R('p1_short'); i=-r['i(Vb)']; m=r.t>50e-3; i2t=np.cumsum(i[m][1:]**2*np.diff(r.t[m])); tt=r.t[m][1:]-50e-3; p=(r['v(%s)'%G]-r['v(%s)'%O])*np.clip(i,0,None)
for lim in (5,20): 
    k=np.where(i2t>lim)[0]; print('I2t',lim,'A2s:',tt[k[0]]*1e3 if len(k) else None,'ms')
rep('P1 95 V cutoff','VBAT_SW short on the board',None,f'current {i[m].max():.0f} A, Q1 power {p[m].max():.0f} W, energy in 1 ms {r.integ(p,50e-3,51e-3):.2f} J')
json.dump(RES,open('res_p1.json','w',encoding='utf-8'),ensure_ascii=False)
