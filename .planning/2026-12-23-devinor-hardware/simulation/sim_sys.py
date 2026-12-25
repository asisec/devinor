from simlib import *
import re,sys
src=open('sim_p1.py',encoding='utf-8').read()
P1R=' '.join([rng('C',1,11),rng('D',1,5),'F1',rng('Q',1,3),rng('R',1,14),'U1','C19',rng('C',20,24)])
P5R=' '.join(['R15 R16 R17 C12 Q4 C16 C17 C50 C51 C52 C134',rng('C',53,68),rng('R',57,69),'F2 U5 U6 U7 U8 U19 R115 R114 R119 C127 C128 C129'])
P3R='C33 C34 C35 C36 C37 R34 R35 R123 C135'
P4R='C38 C39 C40 C41 C42 C43 C45 C46 C47 D7 L3 Q9 R37 R38 R39 R40 R41 R42 R43 R44 R45 R46 R47 U4'
P9R=' '.join(['F3','D11',rng('Q',13,19),rng('R',89,111),'R120 R121 R122','D12 D13 D14 D15',rng('C',116,122),'K1'])
P10R='U17 U18 R112 R113 C123 C124 C125 C126'
allr=[]
for x in (P1R,P5R,P3R,P4R,P9R,P10R):
    for k in x.split():
        if k not in allr and k in P: allr.append(k)
ov={**{c:22e-6*.6 for c in('C16','C17','C58','C59','C60','C65','C66','C67')},**{c:10e-6*.6 for c in 'C50 C51 C54 C55 C56 C62 C63 C128'.split()},**{f'C{i}':22e-6*.55 for i in range(33,37)},'U8':.05,'K1':0,'C135':4e-6}
pw=lambda *a: 'PWL('+' '.join(f'{x:g}' for x in a)+')'
def pul(t,w,h=3.3): return pw(0,0,t,0,t+1e-6,h,t+w,h,t+w+1e-6,0)
b=pin('F1.1') if 'F1' in P else 'n_bat_in'
def mk(i3=.15,hmi=.3,lto=4.4,bat=pw(0,0,5e-3,0,5.1e-3,72,.36,72,.3601,100,.4,100,.4001,72,.46,72,.4601,0),sw=pw(0,1,.46,1,.4601,0),il=3.8): return f"""{block(' '.join(allr),ov)}
Vbat vb0 0 {bat}
Sb vb0 vb1 sb 0 SBAT
.model SBAT SW(vt=.5 vh=.1 ron=0.05 roff=100meg)
Vsb sb 0 {sw}
Rbx vb1 n_bat_in 0.05
Sk vb1 key1 sk 0 SKEY
.model SKEY SW(vt=.5 vh=.1 ron=0.05 roff=100meg)
Rky key1 n_key_in 0.3
Cky n_key_in 0 1u
Vsk sk 0 {pw(0,0,.12,0,.121,1)}
Bal alx 0 V = max(0,min(1,(v(n_3v3)-2.9)*20))
Ral alx al 1k
Dal al alx DAL
.model DAL D(is=1e-9 n=0.3 rs=1)
Cal al 0 8u
XB5 n_vbat_sw n_en_5v n_5v BUCKAVG v0=5.0 il={il} tss=3.5m
Rbl n_5v 0 1k
Spg5 {pin('U2.6')} 0 vr5 n_5v PGSB2
Vr5 vr5 0 4.625
Ihys 0 n_en_12v 1u
.model PGSB2 SW (vt=0 vh=0.125 ron=30 roff=1g)
XB12 n_vbat_sw n_en_12v n_12v BUCKAVG v0=12.0 il=6.5 tss=8m ven=1.2 vmin=6 rl=20m
Rbl2 n_12v 0 5k
Vb bb 0 {lto}
Rb bb {pin('J2.1')} 0.06
Rf2x n_vlto 0 1meg
Rntc {pin('J2.3')} 0 10k
B3 n_3v3 0 I = {i3}*max(0,min(1,(v(n_3v3)-1.5)*5))
V12e p12 0 {pw(0,0,.1,0,.1001,1)}
B12e n_pwr12_en 0 V = v(al)>0.6 ? 3.3*v(p12) : 0
Vco co 0 {pw(0,1,.15,1,.1501,0)}
Bco cox 0 V = v(al)>0.6 ? 3.3*v(co) : 3.3
Rco cox n_chg_off 50
Vle le 0 {pw(0,0,.25,0,.2501,1)}
Ble n_lte_pwr_en 0 V = v(al)>0.6 ? 3.3*v(le) : 0
Vlb lb 0 PULSE(0.15 2 .28 10u 10u 577u 4.615m)
B8 n_3v8 0 I = v(lb)*max(0,min(1,(v(n_3v8)-2.8)*5))
Bhe n_hmi_pwr_en 0 V = v(al)>0.6 ? 3.3 : 0
BH n_vhmi 0 I = {hmi}*max(0,min(1,(v(n_vhmi)-0.5)*2))
Vpr p0 0 {pul(.16,.15)}
Rpr p0 n_elock_pre 50
Vun u0 0 {pul(.2,.01)}
Run u0 n_unlock 50
Vlk l0 0 {pul(.32,.01)}
Rlk l0 n_lock 50
Vti t0 0 0
Rti t0 n_tilt_hw 60
Relk n_elock_out 0 20k
Cel n_elock_out 0 47u
Vrc r0 0 {pw(0,0,.23,0,.2301,3.3)}
Rrc r0 n_rcam_en 50
Rst n_strobe_en 0 10k
Brc n_rcam_12v 0 I = 0.8*max(0,min(1,(v(n_rcam_12v)-6)))
Vrl n_bat_release 0 0"""
V=['v(n_bat_in)','v(n_vbat_sw)','v(n_5v)','v(n_12v)','v(n_vsys)','v(n_3v3)','v(n_3v8)','v(n_vlto)','v(n_vhmi)','v(n_elock_out)','v(xk1.st)','v(n_pwr_src)','i(Vb)','v(n_rcam_12v)','v(n_key_f)','v(n_en_12v)']
F=dict(i3=.35,hmi=.5)
SC={'sy_full':(mk(lto=0,sw=pw(0,1,9,1),bat=pw(0,0,5e-3,0,5.1e-3,72),**F),.36),'sy_ov':(mk(bat=pw(0,0,5e-3,0,5.1e-3,72,.33,72,.3301,100,.38,100,.3801,72),sw=pw(0,1,9,1)),.45),'sy_cut':(mk(bat=pw(0,0,5e-3,0,5.1e-3,72),sw=pw(0,1,.31,1,.3101,0,.38,0,.3801,1)),.46)}
for n,(b,e) in SC.items(): job(n,b,f'5u {e} 0 10u',V,rel='3e-3',ic=True)
if __name__=='__main__':
    go(to=75,par=2); RES.clear(); B='Whole board'; v=lambda r,k,t: r.at(f'v(n_{k})',t); lo=lambda r,k,a,b=9: r.mn(f'v(n_{k})',a,b)
    r=R('sy_full'); rep(B,'Battery plug-in → start-up → key → unlock → charge → LTE (no LTO, all loads)',lo(r,'12v',.28)>11.4 and lo(r,'3v3',.12)>3.2 and v(r,'elock_out',.35)>70,f'12 V min {lo(r,"12v",.28):.2f} V, 5 V min {lo(r,"5v",.28):.2f} V, 3V3 min {lo(r,"3v3",.12):.2f} V, motor line {v(r,"elock_out",.35):.1f} V, EN_12V min {lo(r,"en_12v",.28):.2f} V')
    r=R('sy_ov'); rep(B,'Battery at 100 V for 50 ms while running',r.mx('v(n_vbat_sw)')<96 and lo(r,'3v3',.2)>3.2 and r['v(xk1.st)'][-1]>.5 and v(r,'12v',.445)>11.4,f'board supply max {r.mx("v(n_vbat_sw)"):.1f} V, LTO took over, 3V3 min {lo(r,"3v3",.2):.2f} V, 12 V shut down briefly and came back at {v(r,"12v",.445):.1f} V, motor line stayed on')
    r=R('sy_ov'); rep('P4 charger','LTO charge current while running',.9<r.avg('i(Vb)',.25,.279)<1.1,f'{r.avg("i(Vb)",.25,.279):.2f} A')
    r=R('sy_cut'); rep(B,'Battery drops out for 70 ms while running',lo(r,'3v3',.2)>3.2 and v(r,'5v',.455)>4.8 and r['v(xk1.st)'][-1]>.5,f'VSYS min {lo(r,"vsys",.3):.2f} V, 3V3 min {lo(r,"3v3",.2):.2f} V, LTE supply min {lo(r,"3v8",.3):.2f} V, then 5 V {v(r,"5v",.455):.2f} V, 12 V {v(r,"12v",.455):.1f} V')
    json.dump(RES,open('res_sys.json','w',encoding='utf-8'),ensure_ascii=False)
