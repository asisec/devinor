from simlib import *
PD=pin('Q13.3')
refs=' '.join(['F3','D11',rng('Q',13,19),rng('R',89,111),'R120 R121 R122','D12 D13 D14 D15',rng('C',116,122),'K1'])
BL=lambda st=0,ov={}: block(refs,{**ov,'K1':st})
def pw(*a): return 'PWL('+' '.join(f'{x:g}' for x in a)+')'
def pulse(ts,w,hi=3.3): 
    o=[0,0]
    for t in ts: o+=[t,0,t+1e-6,hi,t+w,hi,t+w+1e-6,0]
    return pw(*o)
def tb(n,key=84,st=0,unlock=[],lock=[],pre=[],tilt=None,elk='Rload n_elock_out 0 47k\nCload n_elock_out 0 47u',mcu='',end=.3,v5='5',ov={},rs=0.1,w=10e-3,tiltsrc=True,step='20u'):
    k=key if isinstance(key,str) else pw(0,0,1e-3,0,1.1e-3,key)
    b=f"""{BL(st,ov)}
Vk kk 0 {k}
Rk kk n_key_in {rs}
V33 n_3v3 0 3.3
V5 v5s 0 {v5}
R5 v5s n_5v 0.05
Vun u0 0 {pulse(unlock,w)}
Run u0 n_unlock 50
Vlk l0 0 {pulse(lock,w)}
Rlk l0 n_lock 50
Vpr p0 0 {pulse(pre,.25)}
Rpr p0 n_elock_pre 50
{elk}
"""+(f"Vti t0 0 {tilt or 0}\nRti t0 n_tilt_hw 60\n" if tiltsrc else '')+mcu
    job(n,b,f'{step} {end} 0 {step}',['v(n_key_in)','v(n_elock_out)','v(n_lock_perm)','v(n_keyg)','v(n_tilt_hw)','v(xk1.st)','v(n_key_f)','v(n_pre_g)','v(%s)'%PD,'v(n_elock_sns)','v(n_key_sns)','v(n_5v)','v(n_unlk_d)','v(n_lock_d)','i(Vk)','v(n_lock_perm_s)','v(n_tilt_hw_s)'],ic=True)
tb('k_unlock',unlock=[.13],pre=[.1])
tb('k_unlock36',36,unlock=[.13],pre=[.1]); tb('k_unlock95',95,unlock=[.13],pre=[.1])
tb('k_lockkeyon',st=1,lock=[.1])
tb('k_lockkeyon36',36,st=1,lock=[.1])
tb('k_lockkeyoff',0,st=1,lock=[.1])
tb('k_locktilt',st=1,lock=[.15],tilt=pw(0,0,.1,0,.10001,3.3))
tb('k_sw_perm',st=1,lock=[.1],mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_lock_perm_s 30')
tb('k_sw_tilt',st=1,lock=[.1],mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_tilt_hw_s 30')
tb('k_sw_tilt_nou12',st=1,lock=[.1],tiltsrc=False,mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_tilt_hw_s 30')
tb('k_sw_both36',36,st=1,lock=[.1],mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_tilt_hw_s 30\nRs2 z1 n_lock_perm_s 30')
tb('k_powerloss',st=1,v5=pw(0,5,.1,5,.101,0))
tb('k_short',pre=[.1],elk='Rload n_elock_out 0 0.05',step='5u')
tb('k_nopre',unlock=[.1],step='2u',end=.12)
tb('k_dip',pw(0,0,1e-3,0,1.1e-3,72,.1,72,.1001,30,.12,30,.1201,72),st=1,lock=[.105])
tb('k_dip20',pw(0,0,1e-3,0,1.1e-3,72,.05,72,.0501,0,.06,0,.0601,72),st=1,lock=[.055])
tb('k_v5low',v5='4.4',unlock=[.13],pre=[.1])
tb('k_spike',pw(0,0,1e-3,0,1.1e-3,84,.1,84,.100001,150,.101,150,.101001,84),st=1,rs=2,step='1u',end=.12)
tb('k_surge',pw(0,0,1e-3,0,1.1e-3,84,.1,84,.100001,180,.101,180,.101001,84),st=1,rs=10,step='1u',end=.12)
tb('k_retry',unlock=[.13],pre=[.1,.4],end=.8)
tb('k_prestuck',mcu='',elk='Rload n_elock_out 0 1k',pre=[],end=.8,ov={}); 
go(par=2)
def st(n,t): return R(n).at('v(xk1.st)',t)
B='P9 kilit'
for n,v in (('k_unlock36',36),('k_unlock',84),('k_unlock95',95)):
    r=R(n); a=r.at('v(n_elock_out)',.125); rep(B,f'{v} V: ön şarj + kilit açma',r.at('v(xk1.st)',.2)>.5 and r.at('v(n_elock_out)',.25)>v-1 and a>.8*v,f'röle açtı, çıkış {r.at("v(n_elock_out)",.25):.1f} V; röle kapanırken fark {v-r.at("v(n_elock_out)",.1315):.1f} V; ELOCK_SNS {r.at("v(n_elock_sns)",.29):.2f} V; 5 ms sonra ELOCK_SNS {r.at("v(n_elock_sns)",.105):.2f} V; giriş akımı en çok {-r.mn("i(Vk)",2e-3):.2f} A')
for n,t in (('k_lockkeyon','Seyirde (84 V) hatalı LOCK darbesi'),('k_lockkeyon36','Seyirde (36 V) hatalı LOCK darbesi'),('k_sw_perm','Yazılım LOCK_PERM_S bacağını 3,3 V sürüyor + LOCK'),('k_sw_tilt','Yazılım TILT_HW_S bacağını 3,3 V sürüyor + LOCK'),('k_sw_tilt_nou12','Aynısı, U12 bağlı değilken'),('k_sw_both36','36 V, yazılım iki bacağı birden sürüyor + LOCK')):
    r=R(n); rep(B,t,r.at('v(xk1.st)',.25)>.5 and r.at('v(n_elock_out)',.25)>30,f'motor hattı {"KESİLMEDİ" if r.at("v(xk1.st)",.25)>.5 else "KESİLDİ"}; LOCK_PERM en çok {r.mx("v(n_lock_perm)",.05,.12):.2f} V, kilit bobini {r.at("v(n_5v)",.105)-r.at("v(n_lock_d)",.105):.2f} V')
r=R('k_lockkeyoff'); rep(B,'Kontak kapalı, park kilidi',r.at('v(xk1.st)',.25)<.5,f'LOCK_PERM {r.at("v(n_lock_perm)",.1):.2f} V, kilitlendi')
r=R('k_locktilt'); rep(B,'Kontak açık, U12 devrilme bildirdi + LOCK',r.at('v(xk1.st)',.29)<.5,f'LOCK_PERM {r.at("v(n_lock_perm)",.149):.2f} V; motor hattı kesildi')
r=R('k_powerloss'); rep(B,'Seyirde kartın 5 V beslemesi gidiyor',r.at('v(xk1.st)',.29)>.5 and r.at('v(n_elock_out)',.29)>80,f'röle konumunu korudu, çıkış {r.at("v(n_elock_out)",.29):.1f} V')
r=R('k_short'); d=r['v(n_key_f)']-r['v(%s)'%PD]; i=-r['i(Vk)']; e=r.integ((r['v(%s)'%PD])**2/100); eq=r.integ(d*np.clip(i,0,None),.1,.3); rep(B,'Çıkış kısa devre iken ön şarj',r.mx('v(n_elock_sns)')<.2,f'akım {r.mx("v(%s)"%PD)/100:.2f} A, R93 enerjisi {e:.1f} J, Q13 {eq*1e3:.0f} mJ; süre {(lambda m: r.t[m][-1]-r.t[m][0])(r["v(%s)"%PD]>5)*1e3:.0f} ms; ELOCK_SNS {r.mx("v(n_elock_sns)"):.2f} V')
r=R('k_nopre'); rep(B,'Ön şarj atlanırsa (yazılım hatası)',None,f'röle kontağından {-r.mn("i(Vk)",.1):.0f} A tepe akım')
r=R('k_dip'); rep(B,'Seyirde akü 72→30 V çöküyor + LOCK',r.at('v(xk1.st)',.29)>.5,f'LOCK_PERM en çok {r.mx("v(n_lock_perm)",.1,.12):.2f} V')
r=R('k_dip20'); rep(B,'Kontakta 10 ms temassızlık + tam o anda LOCK',None,f'röle {"açık kaldı" if r.at("v(xk1.st)",.29)>.5 else "KİLİTLENDİ"}; LOCK_PERM en çok {r.mx("v(n_lock_perm)",.05,.062):.2f} V')
r=R('k_v5low'); rep(B,'5 V hattı 4,4 V iken açma',r.at('v(xk1.st)',.29)>.5,f'bobin {r.at("v(n_5v)",.137)-r.at("v(n_unlk_d)",.137):.2f} V (en az 3,75 V gerekir)')
r=R('k_spike'); rep(B,'Kontak hattında 150 V, 1 ms darbe',r.mx('v(n_key_f)')<150 and r.mx('v(n_key_sns)')<3.6 and r.mx('v(n_keyg)')<20,f'KEY_F {r.mx("v(n_key_f)"):.0f} V (Q13 sınırı 150 V), KEYG {r.mx("v(n_keyg)"):.1f} V, KEY_SNS {r.mx("v(n_key_sns)"):.2f} V, F3 akımı {-r.mn("i(Vk)",.09):.0f} A')
r=R('k_surge'); rep(B,'Kontak hattında 180 V (10 ohm), 1 ms darbe',r.mx('v(n_key_f)')<150,f'KEY_F {r.mx("v(n_key_f)"):.0f} V (Q13 sınırı 150 V)')
r=R('k_prestuck'); rep(B,'Kontak açılırken ön şarjın kendiliğinden tetiklenmesi',r.mx('v(n_elock_out)')<5,f'çıkışta en çok {r.mx("v(n_elock_out)"):.2f} V')
json.dump(RES,open('res_lock.json','w',encoding='utf-8'),ensure_ascii=False)
