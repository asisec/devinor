"""P11-P12: LTE açma tuşu, SIM, anten yolları, GNSS besleme, mikrofon ve LTE ses yolu, I2C. Parça değerleri EasyEDA ağ listesinden."""
from simek import *
n=lambda net: nn(net)
# --- açma tuşu: STM32 pini (açılışta yüksek empedans + 1 uA kaçak), modül içi 50k - VBAT
job('l_key',f"""{block('Q20 R124')}
V38 vb 0 3.8
Rpu vb {n('LTE_KEY')} 50k
Cpu {n('LTE_KEY')} 0 100p
Vg g 0 PWL(0 0 5m 0 5.001m 3.2 60m 3.2 60.001m 0)
Sg g {n('LTE_PWRKEY')} en 0 SWI
Ven en 0 PWL(0 0 2m 0 2.001m 1)
Ilk 0 {n('LTE_PWRKEY')} 1u""",'10u 70m 0 50u',[f"v({n('LTE_KEY')})",f"v({n('LTE_PWRKEY')})"])
# --- SIM: veri hattı 4k7 içten çekme, diyot 80/100 pF, kart 30 pF; saat 3,25 ve 4,8 MHz, sürücü 50 ohm
def sim(nm,vdd,ct,cc=30e-12):
    job('l_simd'+nm,f"""{block('R127')}
Vd vd 0 {vdd}
Rp vd {n('SIM_IO')} 4.7k
Cm {n('SIM_IO')} 0 15p
Cd {n('SIM_IO_J')} 0 {ct+cc+10e-12}
Sd {n('SIM_IO_J')} 0 g 0 SWI
Vg g 0 PULSE(1 0 1u 5n 5n 10u 20u)""",'2n 15u 0 5n',[f"v({n('SIM_IO')})",f"v({n('SIM_IO_J')})"])
    job('l_simc'+nm,f"""{block('R126')}
Vc c 0 PULSE(0 {vdd} 0.1u 3n 3n {1/4.8e6/2-3e-9} {1/4.8e6})
Rc c {n('SIM_CLK')} 50
Cm {n('SIM_CLK')} 0 10p
Cd {n('SIM_CLK_J')} 0 {ct+cc+10e-12}""",'0.5n 1.2u 0 0.5n',[f"v({n('SIM_CLK_J')})"])
CJ={'SMF05CT1G':100e-12,'USBLC6-2SC6':5e-12}[P['D18']['mpn']]
SIMS={'_18':(1.8,CJ),'_30':(3.0,CJ)}
for k,(v,c) in SIMS.items(): sim(k,v,c)
# --- GNSS anten: 47 nH (öz rezonans 1,7 GHz varsayımı), D20 0,4 pF, 50 ohm anten ve alıcı
Lp=1/((2*np.pi*1.7e9)**2*47e-9)
bias=lambda extra: block(('R133 R160' if 'R160' in P else 'R133')+' C154 C155').replace(' 0.01',' 0.03')+f"""
{extra}
L6 {n('GNSS_BIAS') if 'n_gnss_bias'==P['L6']['pin']['1'] else P['L6']['pin']['1']} la 47n
RL6 la {P['L6']['pin']['2']} 1.2
CL6 {P['L6']['pin']['1']} {P['L6']['pin']['2']} {Lp}
CD20 {P['D20']['pin']['1'] if P['D20']['pin']['1']!='0' else P['D20']['pin']['2']} 0 0.4p"""
NR=2 if 'R160' in P else 1; ant=pin('J14.1'); vrf=pin('U23.14')
acjob('l_gant',bias('')+f"""
Vs s 0 AC 2
Rs s {ant} 50
RL {ant} 0 50
Vrf vr 0 3.2
Rrf vr {vrf} 1""",'lin 400 1.4g 1.8g',[f'v({ant})',f"v({P['L6']['pin']['1']})",f'v({vrf})'])
for k,i in (('10','10m'),('25','25m')):
    job('l_gdc'+k,bias('')+f"""
Vrf vr 0 PWL(0 0 10u 3.2)
Rrf vr {vrf} 1
Ia {ant} 0 PWL(0 0 40u 0 60u {i})""",'0.2u 400u 0 0.5u',[f'v({ant})','i(Vrf)'])
job('l_gsh',bias('')+f"""
Vrf vr 0 3.2
Rrf vr {vrf} 1
Ss {ant} 0 g 0 SWS
.model SWS SW(vt=.5 vh=.1 ron=.05 roff=100meg)
Vg g 0 PWL(0 0 200u 0 200.1u 1)""",'0.2u 1m 0 0.5u',[f'v({ant})','i(Vrf)'])
# --- LTE anten yolu: 0 ohm (0,5 nH), D19 0,3 pF; C148/C149 takılı değil
acjob('l_lant',f"""Vs s 0 AC 2
Rs s {n('LTE_ANT')} 50
L130 {n('LTE_ANT')} {n('LTE_RF_J')} 0.5n
CD19 {n('LTE_RF_J')} 0 0.3p
RL {n('LTE_RF_J')} 0 50""",'lin 300 0.6g 2.8g',[f"v({n('LTE_RF_J')})"])
# --- mikrofon: elektret 0,5 mA + 2k2 çıkış direnci, kodlayıcı girişi 10k-20k; FB4/FB5 1k@100 MHz
def fb(r): q=P[r]['pin']; return f"L{r} {q['1']} {r}m 2u\nR{r} {q['1']} {r}m 900\nRd{r} {r}m {q['2']} 0.5\nC{r} {q['1']} {q['2']} 0.3p"
mic=lambda rin: f"""{block('C164 C165 C166 C167 R134 R135')}
{fb('FB4')}
{fb('FB5')}
CD21 {n('MIC_PJ')} 0 0.4p
CD22 {n('MIC_NJ')} 0 0.4p
Vmb {n('MICBIAS')} 0 2.5
Ip {n('MIC_INP')} cmx 0
R1 {n('MIC_INP')} vcm {rin}
R2 {n('MIC_INN')} vcm {rin}
Vcm vcm 0 1.35
Rcmx cmx 0 1g"""
for k,r in (('10','10k'),('20','20k')):
    acjob('l_mic'+k,mic(r)+f"""
Iel {n('MIC_PJ')} {n('MIC_NJ')} DC 0.5m AC 1
Rel {n('MIC_PJ')} {n('MIC_NJ')} 50k""",'dec 40 20 2g',[f"v({n('MIC_INP')})",f"v({n('MIC_INN')})"])
acjob('l_micrf',mic('20k')+f"""
Iel {n('MIC_PJ')} {n('MIC_NJ')} DC 0.5m
Vrf rf 0 AC 1
Rrf rf {n('MIC_PJ')} 50""",'dec 40 1meg 3g',[f"v({n('MIC_PJ')})",f"v({n('MIC_INP')})"])
job('l_micdc',mic('20k')+f"""
Iel {n('MIC_PJ')} {n('MIC_NJ')} 0.5m""",'10u 60m 0 50u',[f"v({n('MIC_PJ')})",f"v({n('MIC_NJ')})"],ic=False)
# --- kodlayıcı -> LTE mikrofon girişi (zayıflatıcı) ve LTE kulaklık -> kodlayıcı
for k,r in (('5','5k'),('30','30k')):
    acjob('l_up'+k,f"""{block('R136 R137 R138 C170 C171 C146 C147')}
Va {n('LINE_P')} x 0 AC 0.5
Vb x2 {n('LINE_N')} 0 AC 0.5
Vc x 0 1.35
Vc2 x2 0 1.35
Ra {n('LTE_MICP')} mc {r}
Rb {n('LTE_MICN')} mc {r}
Rm mc 0 100k""",'dec 40 20 100k',[f"v({n('LTE_MICP')})",f"v({n('LTE_MICN')})"])
acjob('l_dn',f"""{block('C168 C169 C144 C145')}
Va a x 0 AC 0.5
Ra a {n('LTE_EARP')} 16
Vb x b 0 AC 0.5
Rb b {n('LTE_EARN')} 16
Vx x 0 0.9
R1 {n('EAR_INP')} c1 10k
R2 {n('EAR_INN')} c1 10k
Vc1 c1 0 1.35""",'dec 40 20 100k',[f"v({n('EAR_INP')})",f"v({n('EAR_INN')})"])
# --- I2C: 4k7, 60 / 150 pF hat
for c in (60,150):
    job(f'l_i2c{c}',f"""{block('R151 R152')}
V3 n_3v3 0 3.3
Cb {n('AMP_SDA')} 0 {c}p
Cc {n('AMP_SCL')} 0 {c}p
Sd {n('AMP_SDA')} 0 g 0 SWI
Vg g 0 PULSE(1 0 1u 10n 10n 6u 20u)""",'5n 8u 0 10n',[f"v({n('AMP_SDA')})"])
LTES=list(JOBS)
def rise(r,k,v,a=0): return r.cross(k,.9*v,a)-r.cross(k,.1*v,a)
if __name__=='__main__':
    go(to=50,par=6); B='P11 LTE'; G='P12 GNSS'; S='P12 ses'
    r=R('l_key'); k=f"v({n('LTE_KEY')})"; rep(B,'Açma tuşu: STM32 açılırken basılmıyor, komutla tam basılıyor',r.mn(k,0,4.9e-3)>.7*3.8 and r.mx(k,6e-3,59e-3)<.1 and r.at(k,.069)>3,f'STM32 pini boştayken {r.mn(k,0,4.9e-3):.2f} V (sınır 2,66), basılıyken {r.mx(k,6e-3,59e-3)*1e3:.0f} mV (sınır 1140)')
    for s,(v,c) in SIMS.items():
        r=R('l_simd'+s); kk=f"v({n('SIM_IO')})"; t=rise(r,kk,v,.9e-6); lo=r.mn(kk,.5e-6,1e-6); r2=R('l_simc'+s); q=f"v({n('SIM_CLK_J')})"; t2=rise(r2,q,v,.31e-6 if v else 0)
        rep(B,f'SIM {v} V, koruma diyodu {c*1e12:.0f} pF: veri yükselmesi en çok 1 µs, saat en çok 50 ns',t<1e-6 and t2<50e-9,f'veri {t*1e6:.2f} µs, saat {t2*1e9:.0f} ns, veri 0 düzeyi {lo*1e3:.0f} mV')
    f,v=acr('l_gant'); m=(f>1.559e9)&(f<1.61e9); s=db(v[f'v({ant})'])[m]; iso=db(v[f'v({vrf})'])[m]; rep(G,'Anten yolu kaybı 1559–1610 MHz en çok 0,5 dB',s.min()>-.5,f'en çok {-s.min():.2f} dB; besleme bacağına sızma {iso.max():.0f} dB')
    for k,i in (('10',10),('25',25)): r=R('l_gdc'+k); vv=r.at(f'v({ant})',390e-6); rep(G,f'Aktif anten {i} mA çekerken anten gerilimi',vv>2.4 if i>10 else vv>2.7,f'{vv:.2f} V')
    r=R('l_gsh'); i=abs(r.at('i(Vrf)',.9e-3)); rep(G,'Anten kablosu kısa devre',i<.25 and (i/NR)**2*47<.25,f'{i*1e3:.0f} mA (alıcının mutlak sınırı 250 mA), direnç başına {(i/NR)**2*47:.2f} W (sınır 0,25 W)')
    f,v=acr('l_lant'); s=db(v[f"v({n('LTE_RF_J')})"]); rep(B,'LTE anten yolu kaybı 0,6–2,8 GHz en çok 0,5 dB',s.min()>-.5,f'en çok {-s.min():.2f} dB')
    r=R('l_micdc'); vd=r.at(f"v({n('MIC_PJ')})",.055)-r.at(f"v({n('MIC_NJ')})",.055); rep(S,'Elektret mikrofon besleme gerilimi',1<vd<2.5,f'{vd:.2f} V (0,5 mA)')
    for k in('10','20'):
        f,v=acr('l_mic'+k); d=v[f"v({n('MIC_INP')})"]-v[f"v({n('MIC_INN')})"]; g=db(d); g0=np.interp(1e3,f,g); b=(f>=300)&(f<=3400); b2=(f>=100)&(f<=7000); rep(S,f'Mikrofon yolu 300–3400 Hz düz (giriş {k}k)',np.ptp(g[b])<1.5,f'dalgalanma {np.ptp(g[b]):.1f} dB; 100 Hz {np.interp(100,f,g)-g0:.1f} dB, 7 kHz {np.interp(7e3,f,g)-g0:.1f} dB')
    f,v=acr('l_micrf'); a=db(v[f"v({n('MIC_INP')})"]); rep(S,'Mikrofon kablosuna giren LTE/GSM bandı (0,8–2,7 GHz) bastırma',a[(f>8e8)&(f<2.7e9)].max()<-30,f'en az {-a[(f>8e8)&(f<2.7e9)].max():.0f} dB')
    for k in('5','30'):
        f,v=acr('l_up'+k); d=v[f"v({n('LTE_MICP')})"]-v[f"v({n('LTE_MICN')})"]; g=db(d); b=(f>=300)&(f<=3400); rep(S,f'Kodlayıcı → LTE mikrofon girişi (modül girişi {k}k)',np.ptp(g[b])<1.5,f'zayıflatma {-np.interp(1e3,f,g):.1f} dB, 300–3400 Hz dalgalanma {np.ptp(g[b]):.2f} dB; tam seste {1.414*10**(np.interp(1e3,f,g)/20)*1e3:.0f} mV rms')
    f,v=acr('l_dn'); d=v[f"v({n('EAR_INP')})"]-v[f"v({n('EAR_INN')})"]; g=db(d); b=(f>=300)&(f<=3400); rep(S,'LTE kulaklık çıkışı → kodlayıcı 300–3400 Hz düz',np.ptp(g[b])<1.5,f'dalgalanma {np.ptp(g[b]):.2f} dB')
    for c in(60,150): r=R(f'l_i2c{c}'); k=f"v({n('AMP_SDA')})"; t=(r.cross(k,.7*3.3,.9e-6)-r.cross(k,.3*3.3,.9e-6))*1e9; rep(S,f'I2C yükselme süresi, hat {c} pF',t<(300 if c==60 else 1000),f'{t:.0f} ns (400 kHz sınırı 300, 100 kHz sınırı 1000)')
    json.dump(RES,open('res_ltegnss.json','w',encoding='utf-8'),ensure_ascii=False)
