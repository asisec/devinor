"""Ana akü yok, yedek pilden çalışma: siren yükselticisi (sabit güç) + LTE + yeni 3V3 yükleri. P1-P5 devresi EasyEDA ağ listesinden."""
from simlib import *
import sim_pwr as S
from sim_pwr import tb,BUR
JOBS.clear()
C={}
for v in ('4.6','4.0','3.7'):
    for P in (6,12):
        n=f'si_{v.replace(".","")}_{P}'; C[n]=(v,P)
        tb(n,'PWL(0 0 100 0)',lto=f'PWL(0 {v} 100 {v})',lte=BUR,hmi='0.3',hmien='3.3',i3=.3,ic5=1,end=.14,step='2u',tm='5u',extra=f'Vsi si 0 PWL(0 0 70m 0 75m {P} 100 {P})\nBsi n_vlto 0 I = v(si)/max(v(n_vlto),2)')
if __name__=='__main__':
    go(list(C),to=55,par=6)
    for n,(v,P) in C.items():
        try: r=R(n)
        except Exception as e: print(n,'HATA',str(e)[:200]); continue
        a=.08; vl=r['v(n_vlto)']; i=abs(r.avg('i(Vb)',a,.139)); pk=max(abs(r.mn('i(Vb)',a)),abs(r.mx('i(Vb)',a)))
        print(f'LTO {v} V, siren girişi {P} W: VLTO en az {r.mn("v(n_vlto)",a):.2f}, VSYS en az {r.mn("v(n_vsys)",a):.2f}, 3V3 en az {r.mn("v(n_3v3)",a):.2f}, 3V8 en az {r.mn("v(n_3v8)",a):.2f}, pil akımı ort {i:.2f} A tepe {pk:.2f} A')
