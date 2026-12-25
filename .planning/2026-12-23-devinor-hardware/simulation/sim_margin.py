"""5 V power margin with the LTE module (A7672X hardware design V1.04, table 46) and handlebar board currents."""
from simlib import *
import sim_pwr as S
from sim_pwr import tb
JOBS.clear(); C={}
I3=.23                                             # 3V3 loads at their data sheet maximum
LTE={'LTE':'PWL(0 0.1 60m 0.1 60.1m 0.713)','LTE+20%':'PWL(0 0.1 60m 0.1 60.1m 0.856)',   # band 1, 23 dBm, typical value and with margin
     'GSM call':'PULSE(0.15 2 60m 10u 10u 577u 4.615m)','GPRS 4 slots':'PULSE(0.1 0.9 60m 10u 10u 2308u 4.615m)'}
HMI={'full':(1.25,.101),'saving':(.77,.015),'off':(0,0)}   # W behind the 3.3 V converter, A of the NFC reader
def case(n,lte,hmi,il,lto='0',end=.2):
    w,a=HMI[hmi]; C[n]=(lte,hmi,il,lto)
    tb(n,'PWL(0 72 100 72)',lto=f'PWL(0 {lto} 100 {lto})',lte=LTE[lte],hmi=f'PWL(0 0 50m 0 50.1m {a})',hmien='3.3' if hmi!='off' else '0',i3=I3,il5=il,end=end,
       extra=f'Vw w 0 PWL(0 0.1 45m 0.1 45.1m {w})\nI5 n_5v 0 PWL(0 0 5m 0 6m 0.04)\nBhp n_vhmi 0 I = v(w)/max(v(n_vhmi),2.5)*max(0,min(1,(v(n_vhmi)-1)*2))')
for il,k in ((2.4,'w'),(3.8,'t')):
    for i,l in enumerate(LTE):
        for h in ('full','saving'): case(f'm5_{k}{i}{h[0]}',l,h,il)
case('m5_w1f_lto','LTE+20%','full',2.4,'4.6'); case('m5_w2f_lto','GSM call','full',2.4,'4.6')
if __name__=='__main__':
    import sys
    names=sys.argv[1:] or list(C); go(names,to=55,par=2); RES.clear()
    for n in names:
        try: r=R(n)
        except Exception as e: print(n,'ERROR',str(e)[:160]); continue
        l,h,il,lto=C[n]; a=.09; lo=lambda k:r.mn(f'v(n_{k})',a); p5=r['v(n_5v)']
        rep('P2 5 V margin, LTE and handlebar',f'{l}, handlebar {h}, LM5013 {il} A, '+('no LTO' if lto=='0' else f'LTO {lto} V'),lo('3v3')>3.2 and lo('3v8')>3.4,
            f'5V {lo("5v"):.2f}..{r.mx("v(n_5v)",a):.2f} V, VSYS min {lo("vsys"):.2f} V, 3V3 min {lo("3v3"):.2f} V, 3V8 min {lo("3v8"):.2f} V, VHMI min {lo("vhmi"):.2f} V, from LTO {abs(r.avg("i(Vb)",a,.199)) if lto!="0" else 0:.2f} A')
    json.dump(RES,open('res_margin.json','w',encoding='utf-8'),ensure_ascii=False)
