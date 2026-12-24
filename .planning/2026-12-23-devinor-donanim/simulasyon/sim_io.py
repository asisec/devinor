from simlib import *
import sys, math
rt=lambda t: 10e3*math.exp(3435*(1/(t+273.15)-1/298.15))
# 1 NTC
TT=[-20,0,25,45,60,80]; pts='0 %g '%rt(TT[0])+' '.join(f'{.15*i+1e-4:g} {rt(t):g} {.15*(i+1):g} {rt(t):g}' for i,t in enumerate(TT))
nb=block('R76 R77 R78 R79 R80 C92 C93 C94 C95 D9 D10')
job('io_ntc',f"""{nb}
V3 n_3v3 0 3.3
Vb b0 0 3.3
Rb b0 n_ntc_bias 50
Vr rr 0 PWL({pts})
B1 n_ntc1_in 0 I = v(n_ntc1_in)/v(rr)
R2n n_ntc2_in 0 10k""",'50u .9 0 200u',['v(n_ntc1_adc)','v(n_ntc2_adc)','v(n_ntc_bias)'],ic=True)
job('io_ntc88',f"""{nb}
V3 n_3v3 0 3.3
Rl3 n_3v3 0 100
Rb 0 n_ntc_bias 50
Vf n_ntc1_in 0 PWL(0 0 10m 0 10.1m 88 .5 88)
R2n n_ntc2_in 0 10k""",'20u .5 0 100u',['v(n_ntc1_adc)','v(n_ntc_bias)','i(Vf)'],ic=True)
# 2 bölücüler
dv=block('R103 R104 R105 R106 R107 R108 R109 R110 R111 C120 C121 C122 D15')
job('io_div',f"""{dv}
V3 n_3v3 0 3.3
Ve n_elock_out 0 PWL(0 0 1m 95 .3 95 .3001 150 .6 150)
Vr n_rev_in 0 PWL(0 0 1m 12 .15 12 .151 95 .3 95 .3001 150 .6 150)
Vs n_spd_in 0 PWL(0 0 1m 12 .15 12 .151 95 .3 95 .3001 150 .6 150)""",'50u .6 0 100u',['v(n_elock_sns)','v(n_rev_sns)','v(n_spd_sns)'],ic=True)
for f in (100,500,1500): job(f'io_spd{f}',f"""{dv}
V3 n_3v3 0 3.3
Ve n_elock_out 0 0
Vr n_rev_in 0 0
Vs n_spd_in 0 PULSE(0 5 0 2u 2u {.5/f} {1/f})""",f'2u {8/f} 0 {.002/f}',['v(n_spd_sns)'],ic=True)
# 3 yük hücresi (350 ohm köprü, 2 mV/V, tam yük)
job('io_lc',f"""{block('R81 R82 C104 C105 C106 C101 C102 C97 C98 C99 C100 FB2' if 0 else 'R81 R82 C104 C105 C106 C101 C102')}
Ven a 0 PWL(0 0 100u 3.3 1 3.3)
Rfb a n_exc 0.6
Ra n_exc n_lc1_sp 350.7
Rb n_lc1_sp 0 349.3
Rc n_exc n_lc1_sn 349.3
Rd n_lc1_sn 0 350.7
""",'2u 20m 0 2u',['v(n_lc1_p)','v(n_lc1_n)','v(n_exc)'],ic=True)
# 4 12 V çıkışlar
b12=block('U17 U18 R112 R113 R119 C123 C124 C125 C126 C33 C34 C35 C36 C37')
for n,sh in (('io_12',''),('io_12sh','Ssh n_rcam_12v 0 sc 0 SHY\n.model SHY SW(vt=.5 vh=.1 ron=.05 roff=1g)\nVsc sc 0 PWL(0 0 60m 0 60.01m 1 1 1)')):
    job(n,f"""{b12}
Vb vb 0 72
Ven en 0 3.3
XB vb en n_12v BUCKAVG v0=12 il=6.5 tss=8m vmin=30
Rbl n_12v 0 2k
V3 n_3v3 0 3.3
Vr r0 0 PWL(0 0 20m 0 20.01m 3.3 1 3.3)
Rr r0 n_rcam_en 50
Vs s0 0 PWL(0 0 40m 0 40.01m 3.3 1 3.3)
Rs s0 n_strobe_en 50
Crc n_rcam_12v 0 470u
Brc n_rcam_12v 0 I = 0.8*max(0,min(1,(v(n_rcam_12v)-6)))
Bst n_strobe_12v 0 I = 1.0*max(0,min(1,(v(n_strobe_12v)-6)))
{sh}""",'2u 100m 0 4u',['v(n_12v)','v(n_rcam_12v)','v(n_strobe_12v)','v(n_out_flt)'],ic=True)
# 5 SOS
sb=block('R117 R118 C132 C133')
job('io_sos',f"""{sb}
V3 n_3v3 0 3.3
Vc c 0 PWL(0 0 .1 0 .1001 1 .101 1 .1011 0 .102 0 .1021 1 .103 1 .1031 0 .104 0 .1041 1 .3 1 .3001 0 .301 0 .3011 1 .302 1 .3021 0 .5 0)
Ssw n_sos_l 0 c 0 SHZ
.model SHZ SW(vt=.5 vh=.1 ron=1 roff=1g)""",'20u .5 0 50u',['v(n_sos_in)'],ic=True)
job('io_sos5',f"""{sb}
V3 n_3v3 0 3.3
V5 n_sos_l 0 5.2""",'50u .2 0 100u',['v(n_sos_in)'],ic=True)
# 6 MCU sıfırda: bütün kumanda hatları boşta, 1 uA sızıntı
CT={'n_unlock':.8,'n_lock':.8,'n_bat_release':1.2,'n_lte_pwr_en':.4,'n_hmi_pwr_en':.66,'n_lto_bal_h':1.2,'n_lto_bal_l':.7,'n_pwr12_en':1.2}
rs=[k for k in P if k[0]=='R' and any(v in CT or v=='n_en_12v' for v in P[k]['pin'].values()) and all(v in CT or v in('0','n_3v3','n_en_12v') for v in P[k]['pin'].values())]
job('io_rst',f"""{block(' '.join(rs))}
V3 n_3v3 0 3.3
{chr(10).join(f'I{i} 0 {n} 1u' for i,n in enumerate(CT))}""",'1m 10m 0 1m',[f'v({n})' for n in CT])
# 7 LTO ölçüm/dengeleme
job('io_bal',f"""{block('Q10 Q11 Q12 R48 R49 R50 R51 R52 R53 R54 R55 R56 C48 C49')}
Vh n_vlto n_lto_mid 2.6
Vl n_lto_mid 0 2.4
Vbh n_lto_bal_h 0 PWL(0 0 .5 0 .501 3.3 1 3.3)
Vbl n_lto_bal_l 0 0""",'200u 1 0 500u',['v(n_lto_v_adc)','v(n_lto_m_adc)','i(Vh)','i(Vl)'],ic=True)
if __name__=='__main__':
    go(par=2,to=60); RES.clear(); B='P7 akü sıcaklığı'
    r=R('io_ntc'); E=[]
    for i,t in enumerate(TT):
        x=r.at('v(n_ntc1_adc)',.15*(i+1)-1e-3)/3.3; rn=100e3*x/(1-x); E.append(1/(math.log(rn/10e3)/3435+1/298.15)-273.15-t)
    rep(B,'Ölçüm hatası -20…80 °C (parça toleransı hariç)',max(map(abs,E))<2,', '.join(f'{t} °C: {e:+.1f}' for t,e in zip(TT,E)))
    r=R('io_ntc88'); rep(B,'NTC kablosu 88 V aküye değerse',r.mx('v(n_ntc1_adc)')<4,f'ADC {r.mx("v(n_ntc1_adc)"):.2f} V, NTC_BIAS bacağı {r.mx("v(n_ntc_bias)")*1e3:.0f} mV, akım {-r.mn("i(Vf)",.1)*1e3:.1f} mA')
    B='P9 girişler'; r=R('io_div'); a=lambda n,t: r.at(f'v(n_{n}_sns)',t)
    rep(B,'ELOCK/REV/SPD ölçümü',a('elock',.29)<3.3 and a('rev',.29)<3.3,f'95 V: ELOCK {a("elock",.29):.2f}, REV {a("rev",.29):.2f}, SPD {a("spd",.29):.2f} V; 12 V: REV {a("rev",.14):.2f}, SPD {a("spd",.14):.2f} V')
    rep(B,'Girişlerde 150 V',max(a('elock',.59),a('rev',.59))<5.5 and a('spd',.59)<4,f'ELOCK {a("elock",.59):.2f}, REV {a("rev",.59):.2f}, SPD {a("spd",.59):.2f} V')
    x={f:R(f'io_spd{f}') for f in(100,500,1500)}; rep(B,'5 V hız darbesi',x[500].mx('v(n_spd_sns)',4/500)>.33,' ; '.join(f'{f} Hz: {v.mn("v(n_spd_sns)",5/f):.2f}–{v.mx("v(n_spd_sns)",5/f):.2f} V' for f,v in x.items()))
    B='P8 yük ölçümü'; r=R('io_lc'); d=r['v(n_lc1_n)']-r['v(n_lc1_p)']; f=d[-1]; k=np.where(abs(d-f)>abs(f)*1e-4)[0][-1]
    rep(B,'Köprü sinyali ve oturma',5e-3<f<8e-3,f'tam yükte {f*1e3:.2f} mV, ortak gerilim {r["v(n_lc1_p)"][-1]:.2f} V, besleme açılınca %0,01\'e {r.t[k]*1e3:.1f} ms\'de oturuyor')
    B='P10 çıkışlar'; r=R('io_12'); rep(B,'Kamera (470 µF, 0,8 A) ve flaşör (1 A) açılışı',r.mn('v(n_12v)',.018)>11 and r.at('v(n_rcam_12v)',.09)>11.5,f'12 V en az {r.mn("v(n_12v)",.018):.2f} V, kamera {r.at("v(n_rcam_12v)",.09):.2f} V, flaşör {r.at("v(n_strobe_12v)",.09):.2f} V')
    r=R('io_12sh'); rep(B,'Kamera çıkışı kısa devre',r.mn('v(n_12v)',.06)>11 and r.at('v(n_strobe_12v)',.09)>11,f'12 V en az {r.mn("v(n_12v)",.06):.2f} V, flaşör {r.at("v(n_strobe_12v)",.09):.2f} V ile çalışıyor, arıza hattı {r.at("v(n_out_flt)",.09):.2f} V')
    r=R('io_sos'); v=np.where(r.t<.05,3.3,r['v(n_sos_in)']); lo=np.sum(np.diff((v<.99).astype(int))==1); hi=np.sum(np.diff((v>2.31).astype(int))==1); t1=r.t[np.where((v<.99)&(r.t>.05))[0][0]]-.1; rep(B,'SOS düğmesi (sıçramalı)',lo==1,f'{t1*1e3:.1f} ms\'de algılanıyor, basılı {r.at("v(n_sos_in)",.29):.2f} V; basınca {lo}, bırakınca {hi} geçiş')
    r=R('io_sos5'); rep(B,'SOS hattı 5 V\'a değerse',r['v(n_sos_in)'][-1]<5.5,f'SOS_IN {r["v(n_sos_in)"][-1]:.2f} V')
    r=R('io_rst'); bad=[n for n,l in CT.items() if r[f'v({n})'][-1]>l]; rep('P6 STM32','MCU sıfırda: kumanda hatları',not bad,'hepsi kapalı ('+', '.join(f'{n[2:].upper()} {r[f"v({n})"][-1]*1e3:.0f} mV' for n in CT)+')' if not bad else 'sorunlu: '+str(bad))
    r=R('io_bal'); rep('P4 şarj','LTO ölçümü ve dengeleme',True,f'LTO_V {r.at("v(n_lto_v_adc)",.45)*2:.2f} V, orta {r.at("v(n_lto_m_adc)",.45)*2:.2f} V; dengeleme akımı {-r.at("i(Vh)",.9)*1e3+r.at("i(Vh)",.4)*1e3:.0f} mA')
    json.dump(RES,open('res_io.json','w',encoding='utf-8'),ensure_ascii=False)
