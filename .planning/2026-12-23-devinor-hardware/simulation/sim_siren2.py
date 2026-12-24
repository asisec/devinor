"""Lowest backup pack voltage that keeps 3V3 up while the siren and LTE run."""
from simlib import *
import sim_pwr as S
from sim_pwr import tb,BUR
JOBS.clear(); C={}
for mod,lte in (('GSM',BUR),('LTE','0.6'),('NONE','0')):
    for P in (4,6,8):
        for v in {'GSM':(3.7,3.8,3.9,4.0),'LTE':(3.4,3.5,3.6,3.7),'NONE':(3.2,3.3,3.4,3.5)}[mod]:
            if P==4 and mod!='GSM': continue
            n=f'sj_{mod}_{P}_{int(v*10)}'; C[n]=(mod,P,v)
            tb(n,'PWL(0 0 100 0)',lto=f'PWL(0 {v} 100 {v})',lte=lte,hmi='0.3',hmien='3.3',lteen='3.3' if mod!='NONE' else '0',i3=.3,ic5=1,end=.12,step='4u',tm='10u',extra=f'Vsi si 0 PWL(0 0 70m 0 75m {P} 100 {P})\nBsi n_vlto 0 I = v(si)/max(v(n_vlto),2)')
if __name__=='__main__':
    go(list(C),to=55,par=6)
    for n,(m,P,v) in C.items():
        try: r=R(n)
        except Exception as e: print(n,'ERROR',str(e)[:120]); continue
        a=.08; print(f'{m:4} siren {P} W, pack {v:.1f} V: 3V3 {r.mn("v(n_3v3)",a):.2f}  VSYS {r.mn("v(n_vsys)",a):.2f}  VLTO min {r.mn("v(n_vlto)",a):.2f} avg {r.avg("v(n_vlto)",a,.119):.2f}  current avg {abs(r.avg("i(Vb)",a,.119)):.2f} A', '' if r.mn("v(n_3v3)",a)>3.2 else '  <-- DROPPED')
