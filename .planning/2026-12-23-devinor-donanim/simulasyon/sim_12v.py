from simlib import *
import sys
CO={f'C{i}':22e-6*.55 for i in range(33,37)}
HOT={'U3':(1,1),**{f'C{i}':(22e-6*.55,12) for i in range(33,37)},'C37':(220e-6,12),'C29':(100e-9,1),'C27':(2.2e-6,11.6),'C26':(100e-9,10.8),'C30':(4.7e-9,11.2),'C31':(4.7e-9,-.3),'C32':(47e-12,-.3)}
refs='C26 C27 C28 C29 C30 C31 C32 C33 C34 C35 C36 C37 D6 L2 Q5 Q6 R27 R28 R29 R30 R31 R32 R33 R34 R35 U3'
V=['v(n_12v)','v(n_sw_12v)','v(n_vcc_12v)','v(n_pg_12v)','i(LL2)','i(Vi)','i(Vq5)','i(Vq6)','v(n_ho_12v)','v(n_vbat_sw)','v(n_lo_12v)']
def tb(n,vin,load,end,en='PWL(0 3.3 1 3.3)',ov={},step='0.2u',tm='40n',lin=True,extra=''):
    b=block(refs,{**CO,**ov})
    d5,g5,s5=pin('Q5.5'),pin('Q5.4'),pin('Q5.1'); s6=pin('Q6.1')
    b=b.replace(f'MQ5 {d5} ','MQ5 dq5 ').replace(f'MQ6 {pin("Q6.5")} ','MQ6 dq6 ')
    job(n,f"""{b}
Vq5 {d5} dq5 0
Vq6 {pin("Q6.5")} dq6 0
Vi vi 0 {vin}
Ri vi n_vbat_sw 0.05
Ci n_vbat_sw 0 6u ic={vin}
Vp p0 0 {en}
Rp p0 n_pwr12_en 50
V3 n_3v3 0 3.3
RPU n_3v3 n_pg_12v 1meg
Il n_12v 0 {load}
Dl 0 n_12v DN4148
{extra}""",f'{step} {end} 0 {tm}',V,lin=lin,ic=True)
for v in (36,72,95): tb(f'c12_{v}',v,'PWL(0 1 .4m 1 .405m 4 .8m 4 .805m 0.5)',1.15e-3,ov=HOT)
tb('c12_over',72,'PWL(0 1 .3m 1 .35m 4 2.35m 9)',2.4e-3,ov=HOT)
tb('c12_start',84,'PWL(0 0.1 1 0.1)',2.8e-3,ov={'C29':(25e-9,0)},tm='60n')
tb('c12_off',72,'PWL(0 0.1 1 0.1)',2e-3,'PWL(0 0 1 0)')
for v in (52,84): tb(f'c12_loss{v}',v,'PWL(0 4 1 4)',600e-6,ov=HOT,step='10n',tm='8n',lin=False)
if __name__=='__main__':
    names=sys.argv[1:] or list(JOBS); go(names,par=2,to=100); RES.clear()
    B='P3 12 V'
    for n in names:
        try: r=R(n)
        except Exception as x: print(n,x); continue
        if n in('c12_36','c12_72','c12_95'):
            a=(.3e-3,.39e-3); b=(.6e-3,.79e-3); sw=r['v(n_sw_12v)']; m=(r.t>b[0])&(r.t<b[1]); f=np.sum((sw[m][:-1]<15)&(sw[m][1:]>=15))/(b[1]-b[0])
            rep(B,f'{n[4:]} V giriş: 1→4→0,5 A yük geçişi',11.6<r.avg('v(n_12v)',*b)<12.4 and r.mx('v(n_12v)',.3e-3)<13 and r.mn('v(n_12v)',.3e-3)>11,f'1 A\'de {r.avg("v(n_12v)",*a):.2f} V, 4 A\'de {r.avg("v(n_12v)",*b):.2f} V, dalgalanma {(r.mx("v(n_12v)",*b)-r.mn("v(n_12v)",*b))*1e3:.0f} mV, çökme {r.mn("v(n_12v)",.4e-3):.2f} V, aşma {r.mx("v(n_12v)",.8e-3):.2f} V, {f/1e3:.0f} kHz')
        if n=='c12_over':
            k=np.where((r.t>.36e-3)&(r['v(n_12v)']<11.75))[0]; rep(B,'Aşırı yük 4 → 9 A',None,f'{4+(r.t[k[0]]-.35e-3)/2e-3*5 if len(k) else 99:.1f} A\'de akım sınırına giriyor; bobin tepe {r.mx("i(LL2)",.4e-3):.1f} A')
        if n=='c12_start': rep(B,'84 V, açılış (4 kat hızlandırılmış)',11.6<r.at('v(n_12v)',2.75e-3)<12.4 and r.mx('v(n_12v)')<13,f'çıkış {r.at("v(n_12v)",2.75e-3):.2f} V, en çok {r.mx("v(n_12v)"):.2f} V, bobin tepe {r.mx("i(LL2)"):.1f} A, PG {r.at("v(n_pg_12v)",2.75e-3):.1f} V')
        if n=='c12_off': rep(B,'PWR12_EN = 0',r.mx('v(n_12v)')<.5,f'12 V kapalı kalıyor ({r.mx("v(n_12v)"):.2f} V)')
        if n.startswith('c12_loss'):
            T=4.99e-6; b=(r.t[-1]-10*T,r.t[-1]); ph=r['i(Vq5)']*(r['v(n_vbat_sw)']-r['v(n_sw_12v)']); pl=-(r['i(Vq6)'])*0+r['i(Vq6)']*r['v(n_sw_12v)']
            w=lambda y: r.integ(y,*b)/(b[1]-b[0]); rep(B,f'{n[8:]} V, 4 A: MOSFET kayıpları',None,f'üst Q5 {w(ph):.2f} W, alt Q6 {w(pl):.2f} W; Q5 kapı-kaynak {np.max((r["v(n_ho_12v)"]-r["v(n_sw_12v)"])[r.t>b[0]]):.1f} V, Q6 kapı {r.mx("v(n_lo_12v)",*b):.1f} V; SW tepe {r.mx("v(n_sw_12v)",*b):.0f} V, SW dip {r.mn("v(n_sw_12v)",*b):.1f} V')
    json.dump(RES,open('res_12v_'+names[0]+'.json','w',encoding='utf-8'),ensure_ascii=False)
