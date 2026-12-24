from simlib import *
import sys
refs=' '.join(['R15 R16 R17 C12 Q4 C16 C17 C50 C51 C52',rng('C',53,68),'C134',rng('R',57,69),'F2 U5 U6 U7 U8 U19 R115 R114 R119 C127 C128 C129'])
ov={**{c:22e-6*.6 for c in('C16','C17','C58','C59','C60','C65','C66','C67')},**{c:10e-6*.6 for c in 'C50 C51 C54 C55 C56 C62 C63 C128'.split()}}
V=['v(n_5v)','v(n_vsys)','v(n_3v3)','v(n_3v8)','v(n_vlto)','v(n_pwr_src)','v(n_en_3v3)','v(n_vhmi)','v(n_mux_pr1)','v(n_mux_cp2)','v(n_out_flt)','i(Vb)','v(n_vbat_sw)']
def tb(n,bat,lto='PWL(0 4.6 100 4.6)',lte='0',i3=.2,hmi='0',hmien='0',lteen='3.3',end=1.2,ic5=0,rl=.06,il5=1.4,hot=True,extra='',cx=0,step='5u',tm='10u',rel='0'):
    o=dict(ov)
    if hot:
        o['C12']=(100e-9,2.7); o['U8']=0.005
    job(n,f"""{block(refs,o)}
RC53 n_vsys 0 1meg
Vbat vbx 0 {bat}
Rbat vbx n_vbat_sw 0.2
Vrl n_bat_release 0 {rel}
{f'Cxx n_vsys cxx {cx}' if cx else ''}
{'Rxx cxx 0 0.1' if cx else ''}
XB5 n_vbat_sw n_en_5v n_5v BUCKAVG v0=5.0 il={il5} tss=3m
Rbl n_5v 0 1k
Vb bb 0 {lto}
Rb bb {pin('J2.1')} {rl}
B3 n_3v3 0 I = {i3}*max(0,min(1,(v(n_3v3)-1.5)*5))
Vl lb 0 {lte}
B8 n_3v8 0 I = v(lb)*max(0,min(1,(v(n_3v8)-2.8)*5))
Bal alx 0 V = max(0,min(1,(v(n_3v3)-2.9)*20))
Ral alx al 1k
Dal al alx DAL
.model DAL D(is=1e-9 n=0.3 rs=1)
Cal al 0 {'8u' if hot else '30u'}
Ve lex 0 {lteen}
Bee n_lte_pwr_en 0 V = v(al)>0.6 ? v(lex) : 0
Vh hb 0 {hmi}
BH n_vhmi 0 I = v(hb)*max(0,min(1,(v(n_vhmi)-0.5)*2))
VhE hex 0 {hmien}
Bhe n_hmi_pwr_en 0 V = v(al)>0.6 ? v(hex) : 0
{extra}""",f'{step} {end} 0 {tm}',V,ic=True)
BUR='PULSE(0.15 2 60m 10u 10u 577u 4.615m)'
tb('pw_cold','PWL(0 0 10m 72 100 72)',lto='PWL(0 0 100 0)',lteen='PWL(0 0 .5 0 .501 3.3)',hot=False,end=.8,i3=.15)
tb('pw_coldlto','PWL(0 0 100 0)',lteen='0',hot=False,end=.6,i3=.15)
for v in ('4.6','3.9','3.4'): tb('pw_loss'+v,'PWL(0 72 100m 72 100.1m 0 100 0)',lto=f'PWL(0 {v} 100 {v})',lte=BUR,hmi='0.3',hmien='3.3',ic5=1,end=.2,step='2u',tm='4u')
tb('pw_return','PWL(0 0 100m 0 102m 72 100 72)',lte=BUR,end=.22)
tb('pw_fullnoltotyp','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmi='0.5',hmien='3.3',ic5=1,i3=.35,end=.3,il5=1.4)
tb('pw_drain','PWL(0 0 100 0)',lto='PWL(0 3.5 2.5 3.0 100 3.0)',lte='0.4',hmien='0',end=3,i3=.2,tm='100u',step='20u')
tb('pw_full','PWL(0 72 100 72)',lte=BUR,hmi='0.5',hmien='3.3',ic5=1,i3=.35,end=.3)
tb('pw_fullw','PWL(0 72 100 72)',lte=BUR,hmi='0.5',hmien='3.3',ic5=1,i3=.35,end=.3,il5=1.1)
tb('pw_fullnolto','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmi='0.5',hmien='3.3',ic5=1,i3=.35,end=.3,il5=1.1)
tb('pw_hmishort','PWL(0 72 100 72)',hmien='3.3',hmi='0.2',ic5=1,end=.1,step='2u',tm='3u',extra='Ssh n_vhmi 0 sc 0 SHX\n.model SHX SW(vt=.5 vh=.1 ron=.05 roff=1g)\nVsc sc 0 PWL(0 0 80m 0 80.001m 1 1 1)')
tb('pw_hmishortlto','PWL(0 0 100 0)',lto='PWL(0 3.6 100 3.6)',hmien='3.3',hmi='0.2',lte='0.4',end=.1,step='2u',tm='3u',extra='Ssh n_vhmi 0 sc 0 SHX\n.model SHX SW(vt=.5 vh=.1 ron=.05 roff=1g)\nVsc sc 0 PWL(0 0 80m 0 80.001m 1 1 1)')
tb('fx_nolto14','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,hmi='0.5',i3=.35,il5=1.4)
tb('fx_nolto12','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,hmi='0.5',i3=.35,il5=1.2)
tb('fx_nolto14c','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,hmi='0.5',i3=.35,il5=1.4)
tb('fx_nolto12c','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,hmi='0.5',i3=.35,il5=1.2)
tb('fx_nolto14cc','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,hmi='0.5',i3=.35,il5=1.4,cx=940e-6)
tb('fx_nolto12h','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,il5=1.2,hmi='0.25',i3=.2)
tb('fx_nolto14h','PWL(0 72 100 72)',lto='PWL(0 0 100 0)',lte=BUR,hmien='3.3',ic5=1,end=.2,il5=1.4,hmi='0.25',i3=.2)
tb('fl_3.8g','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.8 100 3.8)',lte=BUR,hmi='0.3',hmien='3.3',end=.2)
tb('fl_3.7g','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.7 100 3.7)',lte=BUR,hmi='0.3',hmien='3.3',end=.2)
tb('fl_3.6g','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.6 100 3.6)',lte=BUR,hmi='0.3',hmien='3.3',end=.2)
tb('fl_3.5g','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.5 100 3.5)',lte=BUR,hmi='0.3',hmien='3.3',end=.2)
tb('fl_3.6l','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.6 100 3.6)',lte='0.7',hmi='0.3',hmien='3.3',end=.2)
tb('fl_3.4l','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.4 100 3.4)',lte='0.7',hmi='0.3',hmien='3.3',end=.2)
tb('fl_3.2l','PWL(0 72 100m 72 100.1m 0 100 0)',lto='PWL(0 3.2 100 3.2)',lte='0.7',hmi='0.3',hmien='3.3',end=.2)
tb('fl_drainmcu','PWL(0 0 100 0)',lto='PWL(0 3.3 .5 3.3 2.5 3.0 100 3.0)',lteen='0',hmien='0',end=2.6,i3=.05,step='20u',tm='100u',rl=.1)
for q in [k for k in JOBS if k[:2]=='fx']: del JOBS[q]
if __name__=='__main__':
    names=sys.argv[1:] or list(JOBS); go(names,par=2,to=100); RES.clear(); B='P5 güç yolu'
    for n in names:
        try: r=R(n)
        except Exception as x: print(n,x); continue
        t0=.075 if 'short' in n else .08; s=lambda k,a=t0,b=None: r.mn(f'v(n_{k})',a) if b is None else r.mn(f'v(n_{k})',a,b)
        if n in('pw_cold','pw_coldlto'):
            k=np.where(r['v(n_3v3)']>3.2)[0]; rep(B,'Soğuk açılış: '+('yalnız ana akü' if n=='pw_cold' else 'yalnız LTO 4,6 V'),len(k) and 3.2<r['v(n_3v3)'][-1]<3.4,f'VSYS {r["v(n_vsys)"][-1]:.2f} V, 3V3 {r["v(n_3v3)"][-1]:.3f} V, {r.t[k[0]]*1e3:.0f} ms\'de hazır, 3V8 {r["v(n_3v8)"][-1]:.2f} V, 3V3 en çok {r.mx("v(n_3v3)"):.2f} V' if len(k) else 'AÇILMADI')
        elif n.startswith('pw_loss') or n=='pw_return':
            rep(B,('Ana akü kesiliyor, LTO '+n[7:]+' V, LTE darbeli' if 'loss' in n else 'Ana akü geri geliyor'),s('3v3')>3.2 and s('3v8')>3.4,f'VSYS en az {s("vsys"):.2f} V, 3V3 en az {s("3v3"):.3f} V, 3V8 en az {s("3v8"):.2f} V, VHMI en az {s("vhmi"):.2f} V; PWR_SRC {r["v(n_pwr_src)"][-1]:.1f} V')
        elif n[:2] in('fx','fl'): rep(B,f'LTO {n[3:6]} V\'a inmişken '+('LTE + GSM darbesi' if n[-1]=='g' else 'yalnız LTE') if n!='fl_drainmcu' else 'LTO bitiyor, yalnız STM32 çalışıyor',None,('çalışıyor' if s('3v3')>3.2 else 'STM32 yeniden başlıyor' if n!='fl_drainmcu' else 'tek seferde temiz kapanıyor')+f', VSYS en az {s("vsys"):.2f} V') if n[:2]=='fl' else print(n,f'5V {s("5v"):.2f} VSYS {s("vsys"):.2f} 3V3 {s("3v3"):.2f} 3V8 {s("3v8"):.2f} VHMI {s("vhmi"):.2f} 3V3 kesilme {np.sum(np.diff((r["v(n_3v3)"]>2.5).astype(int))<0)}')
        elif n=='pw_drain':
            d=np.diff((r['v(n_3v3)']>2.5).astype(int)); rep(B,'LTO boşalıyor (3,5→3,0 V)',None,f'3V3 {np.sum(d<0)} kez söndü, {np.sum(d>0)} kez yeniden açıldı; ilk sönüş LTO {np.interp(r.t[np.where(d<0)[0][0]],[0,2.5],[3.5,3.0]) if (d<0).any() else 0:.2f} V\'ta')
        elif n.startswith('pw_full'):
            lt=-r.integ('i(Vb)' and np.clip(-r['i(Vb)'],0,None),.08,r.t[-1])/(r.t[-1]-.08); rep(B,{'pw_full':'Bütün yükler açık (5 V sınırı 1,4 A)','pw_fullw':'Bütün yükler açık (en zayıf LM5164, 1,1 A)','pw_fullnolto':'Bütün yükler açık, LTO yok, en zayıf LM5164','pw_fullnoltotyp':'Bütün yükler açık, LTO yok'}[n],s('3v3')>3.2 and s('3v8')>3.4,f'5V en az {s("5v"):.2f} V, VSYS en az {s("vsys"):.2f} V, 3V3 en az {s("3v3"):.3f} V, 3V8 en az {s("3v8"):.2f} V, VHMI en az {s("vhmi"):.2f} V; LTO\'dan ort. {abs(lt):.2f} A')
        else: rep(B,'Gidon beslemesi (VHMI) kısa devre, '+('ana akü' if n=='pw_hmishort' else 'LTO 3,6 V'),s('3v3')>3.2,f'VSYS en az {s("vsys"):.2f} V, 3V3 en az {s("3v3"):.3f} V, arıza hattı {r["v(n_out_flt)"][-1]:.2f} V')
    json.dump(RES,open('res_pwr_'+names[0]+'.json','w',encoding='utf-8'),ensure_ascii=False)
