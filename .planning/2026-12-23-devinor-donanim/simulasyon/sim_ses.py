"""P15: ses yükselteci çıkış süzgeci, PVDD beslemesi, siren yükseltici çeviricisi, 12 V <-> siren geçişi, 12 V açılışı (yeni kondansatörlerle)."""
from simek import *
import sys
n=nn; pv,vl,sw=n('PVDD'),n('VLTO'),n('SIR_SW')
# --- çıkış süzgeci: köprü yük, 4/8 ohm; hoparlör bobini 0,1 mH ile ve saf direnç
LC='L8 L9 C193 C194'; LU='L10 L11 C195 C196'
for nm,refs,a,b,p,q in (('spk',LC,'OUT_AP','OUT_AN','SPK_P','SPK_N'),('ult',LU,'OUT_BP','OUT_BN','ULT_P','ULT_N')):
    for r in(4,8):
        acjob(f's_{nm}{r}',f"""{block(refs)}
Va {n(a)} 0 AC 0.5
Vb 0 {n(b)} AC 0.5
RL {n(p)} {n(q)} {r}""",'dec 60 20 2meg',[f'v({n(p)})',f'v({n(q)})'])
# 384 kHz anahtarlama artığı, 25 kHz ses üstü tam genlik (BD kipleme yaklaşık: iki yarım köprü zıt sinüs)
job('s_pwm',f"""{block(LU)}
Bm m 0 V = 0.85*sin(2*3.14159265*25k*time)
Vt t 0 PULSE(-1 1 0 1.3u 1.3u 1n 2.604u)
Ba {n('OUT_BP')} 0 V = 11.5*(0.5+0.5*tanh(200*(v(m)-v(t))))
Bb {n('OUT_BN')} 0 V = 11.5*(0.5+0.5*tanh(200*(-v(m)-v(t))))
RL {n('ULT_P')} {n('ULT_N')} 8""",'20n 400u 0 20n',[f"v({n('ULT_P')})",f"v({n('ULT_N')})",'i(LL10)'],lin=True)
# --- TPS55340: ortalama akım kipli model. gm 360u, ro 10M, COMP 0,75..2,1 V, akım = (Vc-0,85)/Rs - eğim; ILIM 6,6 A tipik; SS 6 uA
C2='C212' if 'C212' in P else ''
def boost(on,p,vb='4',v12='0',ov={},ex='',rs=.15,il=6.6):
    """COMP, hem 2,1 V hem yumuşak açılış gerilimiyle sınırlı (veri sayfası 7.3.5); FB her zaman 1,229 V ile karşılaştırılıyor. p: yük gücü PWL"""
    cc={'C202':22e-6*.6,'C204':22e-6*.6,'C207':22e-6*.8,**ov}; ss=P['U34']['pin']['4']; cm=n('SIR_COMP')
    return f"""{block('C202 C203 C204 C205 C206 '+C2+' C207 C208 C209 C210 C211 R157 R158 R159 R155 D25',cc)}
Vb vb 0 {vb}
Rb vb {vl} 0.06
Cvl {vl} 0 300u
V12 v12 0 {v12}
R12 v12 {n('12V')} 0.03
Ven ee 0 {on}
Ren ee {n('SIREBST_EN')} 50
Bon ox 0 V = v({n('SIREBST_EN')})>1.2 && v({vl})>2.6 ? 1 : 0
Ro ox on 1k
Co on 0 10n
Bss 0 {ss} I = v(on)>0.5 ? 6u*max(0,min(1,(1.8-v({ss}))*20)) : -0.2m*v({ss})
Bgm 0 {cm} I = v(on)*max(-60u,min(60u,360u*(1.229-v({n('SIR_FB')})))) - (1-v(on))*0.5m*v({cm}) - 2m*max(0,v({cm})-min(2.1,v({ss})+0.02)) + 2m*max(0,0.6*min(1,v({ss})/0.6)*v(on)-v({cm}))
Rgm {cm} 0 10meg
Bir irx 0 V = v(on)*max(0,min({il},(v({cm})-0.85)/{rs}))
Rir irx il 1k
Cir il 0 2n
Bsw 0 {pv} I = v(il)*min(1,0.9*v({vl})/max(v({vl}),v({pv})+0.4))
Bin {vl} 0 I = v(il)
D26x dx {pv} DSS34
RL12 {vl} dx 0.04
Vp pp 0 {p}
Bld {pv} 0 I = v(pp)/max(4.4,v({pv}))*max(0,min(1,(v({pv})-4.2)*5))
{ex}"""
VB=[f'v({pv})',f'v({vl})',f"v({n('SIR_COMP')})",'v(il)','v(on)','i(Vb)']
ON='PWL(0 0 1m 0 1.01m 3.2)'
job('b_start',boost(ON,'0'),'10u 200m 0 20u',VB)
job('b_start54',boost(ON,'0',vb='5.4',rs=.12,il=7.75),'10u 200m 0 20u',VB)
job('b_back',boost(ON,'6',v12='PWL(0 0 100m 0 102m 12)'),'10u 160m 0 20u',VB+[f"v({n('12V')})",'i(V12)'])
job('b_idle',boost('0','0',vb='5.4')+f"\nIq {pv} 0 15u",'1m 40 0 50m',VB)
# --- LM5146 açılışı: yeni 12 V kondansatörleri ile (C176 kamera + D25 arkasında 220+44 uF) ve ortalama 0,5 A yük
import sim_12v as T
from sim_12v import tb,HOT
for k in [k for k in JOBS if k.startswith('c12')]: del JOBS[k]
cc={'C176':22e-6*.55,'C202':22e-6*.55,'C204':22e-6*.55}
tb('s12_start',84,'PWL(0 0.5 1 0.5)',2.8e-3,ov={'C29':(25e-9,0)},tm='60n',extra=block('C176 C202 C204 C206 D25 '+C2,cc).replace(f'DD25 {n("12V")}',f'DD25 {n("12V")}'))
# gerçekçi en ağır an: kapı kilidi/geri görüş ekranı 1 A + kamera 1,2 A + siren 1,8 A tepe
tb('s12_load',72,'PWL(0 1 .3m 1 .305m 4.6 .9m 4.6 .905m 1)',1.2e-3,ov={**HOT,'C176':(22e-6*.55,12),'C202':(22e-6*.55,11.6),'C204':(22e-6*.55,11.6),'C206':(220e-6,11.6)},extra=block('C176 C202 C204 C206 D25 '+C2,{'C212':(220e-6,11.6),'C176':(22e-6*.55,12),'C202':(22e-6*.55,11.6),'C204':(22e-6*.55,11.6),'C206':(220e-6,11.6)}))
if __name__=='__main__':
    names=sys.argv[1:] or list(JOBS); go(names,to=100,par=8); RES.clear(); S='P15 çıkış süzgeci'; B='P15 siren çeviricisi'; p='v('+pv+')'; V='v('+vl+')'
    for nm,t,q1,q2 in (('spk','hoparlör','SPK_P','SPK_N'),('ult','ses üstü','ULT_P','ULT_N')):
        for r in(4,8):
            f,v=acr(f's_{nm}{r}'); g=db(v[f'v({n(q1)})']-v[f'v({n(q2)})']); w=(f>=100)&(f<=20e3); g0=np.interp(1e3,f,g)
            rep(S,f'{t} {r} Ω: 100 Hz–20 kHz düz, 384 kHz bastırılmış',np.ptp(g[w])<2 and np.interp(384e3,f,g)<-20,f'20 kHz {np.interp(2e4,f,g)-g0:+.1f} dB, 25 kHz {np.interp(2.5e4,f,g)-g0:+.1f} dB, en yüksek {g.max()-g0:+.1f} dB ({f[g.argmax()]/1e3:.0f} kHz), 384 kHz {np.interp(384e3,f,g):.0f} dB')
    r=R('s_pwm'); d=r[f"v({n('ULT_P')})"]-r[f"v({n('ULT_N')})"]; m=(r.t>200e-6)&(r.t<=400e-6); x=d[m][:10000]; F=np.abs(np.fft.rfft(x))/len(x)*2; ff=np.fft.rfftfreq(len(x),20e-9); a=lambda f0: F[np.abs(ff-f0).argmin()]
    rep(S,'25 kHz ses üstü, 8 Ω, tam genlik',a(25e3)>8,f'25 kHz {a(25e3):.1f} V tepe, 384 kHz çevresi artık {max(a(384e3),a(359e3),a(409e3)):.2f} V, 768 kHz {a(768e3):.2f} V; bobin tepe akımı {np.abs(r["i(LL10)"]).max():.1f} A (doyum 5,5 A)')
    for k,t in (('b_start','pil 4 V'),('b_start54','pil 5,4 V, en güçlü örnek')):
        r=R(k); rep(B,f'Açılış, yüksüz ({t}): aşma 16 V altında',r.mx(p)<16,f'en çok {r.mx(p):.1f} V (kondansatör 25 V, yükselteç 26,4 V), 8,5 V\'a {(r.cross(p,8.5)-1e-3)*1e3:.0f} ms, pil akımı tepe {r.mx("v(il)"):.1f} A')
    import boostcyc as Y
    from concurrent.futures import ProcessPoolExecutor
    v=lambda r: val(P[r]['val']); cp=sum(v(c) for c in('C206','C212') if c in P); z=(v('R157'),v('C210'),v('C211'))
    COR=[(k,.38,30e-6,vb,il) for k in(.7,1.3) for vb,il in((3.7,5.25),(5.4,7.75))]+[(1.,.29,42e-6,4.0,6.6)]
    with ProcessPoolExecutor(5) as ex: X=list(ex.map(Y.cases,[(*z,*c,cp) for c in COR]))
    w,t=X[:-1],X[-1]; lo=lambda k:min(x[k] for x in w); hi=lambda k:max(x[k] for x in w)
    rep(B,'0,2 → 6 → 0,2 W yük geçişi (çevrim çevrim model, 4 uç durum + tipik)',lo('yuk')>5.5 and hi('kalk')<16,f'en kötü {lo("yuk"):.2f} V, tipik {t["yuk"]:.2f} V, yük kalkınca en çok {hi("kalk"):.1f} V, dalgalanma {hi("dal")*1e3:.0f} mV')
    rep(B,'6 W siren çalarken ana akü sökülüyor (çevirici açık)',lo('kes')>5.5,f'en kötü {lo("kes"):.2f} V, tipik {t["kes"]:.2f} V (yükselteç 4,2 V altında kapanır), sonra {lo("kesv"):.2f} V')
    import boostsel2 as Z
    k=cp/220e-6; q=[Z.loop(x[0],9.0,x[1],x[2],x[3],x[4],*z,x[5],x[6]) for x in Z.CC(k)]; pm=min(x[1] for x in q); gm=min(x[2] for x in q)
    rep(B,f'Kararlılık, {len(q)} uç durum: faz payı en az 45°, kazanç payı en az 10 dB',pm>=45 and gm>=10,f'faz payı {pm:.0f}°, kazanç payı {gm:.0f} dB, geçiş {min(x[0] for x in q)/1e3:.1f}–{max(x[0] for x in q)/1e3:.1f} kHz')
    r=R('b_back'); rep(B,'Siren çalarken ana akü geri geliyor',r.mx(p,.095)<12.5 and r.mx(V)<4.2,f'{r.at(p,.099):.2f} → {r.at(p,.155):.2f} V, pil hattı en çok {r.mx(V):.2f} V, 12 V\'tan tepe {-r.mn("i(V12)",.095):.1f} A')
    r=R('b_idle'); rep(B,'Siren kapalıyken pilden sızma',abs(r.at('i(Vb)',39))<60e-6,f'{abs(r.at("i(Vb)",39))*1e6:.0f} µA, PVDD {r.at(p,39):.1f} V')
    if 's12_start' in names:
        q='v(n_12v)'; r=R('s12_start'); rep('P3 12 V','Yeni kondansatörlerle açılış (4 kat hızlandırılmış, 84 V)',11.6<r.at(q,2.75e-3)<12.4 and r.mx(q)<13,f'{r.at(q,2.75e-3):.2f} V, en çok {r.mx(q):.2f} V, bobin tepe {r.mx("i(LL2)"):.1f} A')
        r=R('s12_load'); rep('P3 12 V','Yeni yüklerle 1 → 4,6 → 1 A',r.mn(q,.25e-3)>11 and r.mx(q,.25e-3)<13,f'en az {r.mn(q,.25e-3):.2f}, en çok {r.mx(q,.25e-3):.2f} V, 4,6 A\'de {r.avg(q,.8e-3,.89e-3):.2f} V')
    json.dump(RES,open('res_ses.json','w',encoding='utf-8'),ensure_ascii=False)
