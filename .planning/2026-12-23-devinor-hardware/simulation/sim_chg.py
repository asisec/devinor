from simlib import *
import sys, math
refs='C38 C39 C40 C41 C42 C43 C45 C46 C47 D7 L3 Q9 R37 R38 R39 R40 R41 R42 R43 R44 R45 R46 R47 U4 F2'
def tb(n,vb,tc=25,off='PWL(0 0 1 0)',v12='PWL(0 0 1m 12 1 12)',ntc=True,end=30e-3):
    rn=10e3*math.exp(3435*(1/(tc+273.15)-1/298.15))
    job(n,f"""{block(refs)}
V12 n_12v 0 {v12}
V3 n_3v3 0 3.3
Vof o0 0 {off}
Rof o0 n_chg_off 50
Rb {pin('J2.1')} bb 40m
Vb bb 0 {vb}
{f"Rntc {pin('J2.3')} 0 {rn}" if ntc else ''}
Rst2 n_chg_stat2 0 1meg""",f'2u {end} 0 2u',['v(n_vlto)','v(n_chg_srp)','v(n_chg_in)','v(n_chg_fb)','v(n_chg_ts)','v(n_chg_vref)','i(Vb)','v(n_chg_mpp)','i(V12)'],ic=True)
for a,v in (('30',3.0),('42',4.2),('50',5.0),('532',5.32),('545',5.45)): tb('ch_v'+a,v)
for t in (-30,-25,-20,0,40,50,54,58,65,75): tb(f'ch_t{t}',4.6,t)
tb('ch_off',4.6,off='PWL(0 3.3 1 3.3)'); tb('ch_nontc',4.6,ntc=False); tb('ch_no12',5.2,v12='PWL(0 0 1 0)'); tb('ch_weak12',4.6,v12='PWL(0 0 1m 9.5 1 9.5)')
if __name__=='__main__':
    go(par=2,to=40); RES.clear(); B='P4 charger'; I=lambda n: R(n).avg('i(Vb)',25e-3,29.9e-3)
    x={a:I('ch_v'+a) for a in('30','42','50','532','545')}
    rep(B,'Current versus pack voltage',.05<x['30']<.15 and .9<x['42']<1.1 and .9<x['50']<1.1 and abs(x['545'])<.02,'3.0 V: %.2f A (precharge), 4.2 V: %.2f A, 5.0 V: %.2f A, 5.32 V: %.2f A, 5.45 V: %.3f A'%tuple(x.values()))
    T={t:I(f'ch_t{t}')>.5 for t in(-30,-25,-20,0,40,50,54,58,65,75)}; rep(B,'Pack temperature protection',None,'charges: '+', '.join(f'{t} °C' for t in T if T[t])+'; does not charge: '+', '.join(f'{t} °C' for t in T if not T[t]))
    rep(B,'CHG_OFF = 1',abs(I('ch_off'))<.01,f'{I("ch_off")*1e3:.1f} mA'); rep(B,'NTC wire open',abs(I('ch_nontc'))<.01,f'charging stops ({I("ch_nontc")*1e3:.1f} mA)')
    r=R('ch_no12'); rep(B,'Reverse current from the pack without 12 V',abs(I('ch_no12'))<.001,f'{-I("ch_no12")*1e6:.0f} uA'); rep(B,'12 V rail sagging to 9.5 V',I('ch_weak12')<.3,f'charge current falls to {I("ch_weak12"):.2f} A (the rail does not collapse)')
    json.dump(RES,open('res_chg.json','w',encoding='utf-8'),ensure_ascii=False)
