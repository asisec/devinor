from simlib import *
import sys
ov={'C12':(100e-9,1.6),'C16':22e-6*.7,'C17':22e-6*.7,'C50':10e-6*.6}
refs='C12 C13 C14 C15 C16 C17 C50 L1 Q4 R15 R16 R17 R18 R19 R20 R21 R22 U2 D28'
FB=pin('R20.2')
def tb(n,vin,load,end=9e-3,rel='0',extra='',ov2={}):
    job(n,f"""{block(refs,{**ov,**ov2})}
Vi vi 0 {vin}
Ri vi n_vbat_sw 0.05
Ci n_vbat_sw 0 5u
Vr n_bat_release 0 {rel}
Il n_5v 0 {load}
Dl 0 n_5v DN4148
Rpu n_3v3x n_en_12v 1meg
V3 n_3v3x 0 3.3
{extra}""",f'0.1u {end} 0 25n',['v(n_5v)','v(n_sw_5v)','v(n_fb_5v)','i(L.XU2.x)' if 0 else 'v(n_en_12v)','v(xu2.ss)','i(LL1)','v(n_vbat_sw)'],lin=True,ic=True)
for v in (36,72,95): tb(f'b5_{v}',v,'PWL(0 0.02 5m 0.02 5.005m 1.4 7m 1.4 7.005m 0.05)')
tb('b5_over',72,'PWL(0 0.02 4.5m 0.02 4.6m 2.5 5m 2.5 7m 4.5)')
tb('b5_weak',72,'PWL(0 0.02 4.5m 0.02 4.6m 2.5 5m 2.5 7m 4.5)',ov2={'U2':('ip',3.7),'L1':33e-6*.8})
tb('b5_rel',72,'PWL(0 0.1)',9e-3,'PWL(0 0 6m 0 6.001m 3.3)')
names=sys.argv[1:] or list(JOBS); go(names,par=2,to=55)
B='P2 5 V'
for n in names:
    try: r=R(n)
    except Exception as x: print(n,x); continue
    if n in('b5_36','b5_72','b5_95'):
        a=(4e-3,4.9e-3); b=(6.3e-3,6.95e-3); sw=r['v(n_sw_5v)']; m=(r.t>b[0])&(r.t<b[1]); f=np.sum((sw[m][:-1]<5)&(sw[m][1:]>=5))/(b[1]-b[0])
        rep(B,f'{n[3:]} V input: start-up, 1.4 A load, load release',4.85<r.avg('v(n_5v)',*b)<5.15 and r.mx('v(n_5v)')<5.5 and r.mn('v(n_5v)',5e-3)>4.6,f'no load {r.avg("v(n_5v)",*a):.3f} V, 1.4 A load {r.avg("v(n_5v)",*b):.3f} V, ripple {(r.mx("v(n_5v)",*b)-r.mn("v(n_5v)",*b))*1e3:.0f} mV, min {r.mn("v(n_5v)",5e-3):.2f} V, max {r.mx("v(n_5v)"):.2f} V, {f/1e3:.0f} kHz')
    if n in('b5_over','b5_weak'):
        k=np.where((r.t>5e-3)&(r['v(n_5v)']<4.75))[0]; rep(B,'Overload: 2.5 A → 4.5 A, '+('typical chip' if n=='b5_over' else 'weakest chip'),None,f'output starts to drop at {2.5+(r.t[k[0]]-5e-3)/2e-3*2 if len(k) else 0:.2f} A; inductor peak current {r.mx("i(LL1)",4e-3):.2f} A')
    if n=='b5_rel': rep(B,'BAT_RELEASE = 1',r.at('v(n_5v)',8.9e-3)<4.5,f'converter stopped, 5 V rail falls to {r.at("v(n_5v)",8.9e-3):.2f} V')
json.dump(RES,open('res_5v.json','w',encoding='utf-8'),ensure_ascii=False)
