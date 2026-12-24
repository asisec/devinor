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
tb('lk_unlock',unlock=[.13],pre=[.1])
tb('lk_unlock36',36,unlock=[.13],pre=[.1]); tb('lk_unlock95',95,unlock=[.13],pre=[.1])
tb('lk_lockkeyon',st=1,lock=[.1])
tb('lk_lockkeyon36',36,st=1,lock=[.1])
tb('lk_lockkeyoff',0,st=1,lock=[.1])
tb('lk_locktilt',st=1,lock=[.15],tilt=pw(0,0,.1,0,.10001,3.3))
tb('lk_sw_perm',st=1,lock=[.1],mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_lock_perm_s 30')
tb('lk_sw_tilt',st=1,lock=[.1],mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_tilt_hw_s 30')
tb('lk_sw_tilt_nou12',st=1,lock=[.1],tiltsrc=False,mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_tilt_hw_s 30')
tb('lk_sw_both36',36,st=1,lock=[.1],mcu='Vs1 z1 0 PWL(0 0 .05 0 .0501 3.3)\nRs1 z1 n_tilt_hw_s 30\nRs2 z1 n_lock_perm_s 30')
tb('lk_powerloss',st=1,v5=pw(0,5,.1,5,.101,0))
tb('lk_short',pre=[.1],elk='Rload n_elock_out 0 0.05',step='5u')
tb('lk_nopre',unlock=[.1],step='2u',end=.12)
tb('lk_dip',pw(0,0,1e-3,0,1.1e-3,72,.1,72,.1001,30,.12,30,.1201,72),st=1,lock=[.105])
tb('lk_dip20',pw(0,0,1e-3,0,1.1e-3,72,.05,72,.0501,0,.06,0,.0601,72),st=1,lock=[.055])
tb('lk_v5low',v5='4.4',unlock=[.13],pre=[.1])
tb('lk_spike',pw(0,0,1e-3,0,1.1e-3,84,.1,84,.100001,150,.101,150,.101001,84),st=1,rs=2,step='1u',end=.12)
tb('lk_surge',pw(0,0,1e-3,0,1.1e-3,84,.1,84,.100001,180,.101,180,.101001,84),st=1,rs=10,step='1u',end=.12)
tb('lk_retry',unlock=[.13],pre=[.1,.4],end=.8)
tb('lk_prestuck',mcu='',elk='Rload n_elock_out 0 1k',pre=[],end=.8,ov={}); 
go(par=2)
def st(n,t): return R(n).at('v(xk1.st)',t)
B='P9 lock'
for n,v in (('lk_unlock36',36),('lk_unlock',84),('lk_unlock95',95)):
    r=R(n); a=r.at('v(n_elock_out)',.125); rep(B,f'{v} V: pre-charge + unlock',r.at('v(xk1.st)',.2)>.5 and r.at('v(n_elock_out)',.25)>v-1 and a>.8*v,f'relay set, output {r.at("v(n_elock_out)",.25):.1f} V; difference at contact closure {v-r.at("v(n_elock_out)",.1315):.1f} V; ELOCK_SNS {r.at("v(n_elock_sns)",.29):.2f} V; ELOCK_SNS after 5 ms {r.at("v(n_elock_sns)",.105):.2f} V; input current max {-r.mn("i(Vk)",2e-3):.2f} A')
for n,t in (('lk_lockkeyon','Faulty LOCK pulse while riding (84 V)'),('lk_lockkeyon36','Faulty LOCK pulse while riding (36 V)'),('lk_sw_perm','Firmware drives LOCK_PERM_S to 3.3 V + LOCK'),('lk_sw_tilt','Firmware drives TILT_HW_S to 3.3 V + LOCK'),('lk_sw_tilt_nou12','Same, with U12 disconnected'),('lk_sw_both36','36 V, firmware drives both pins + LOCK')):
    r=R(n); rep(B,t,r.at('v(xk1.st)',.25)>.5 and r.at('v(n_elock_out)',.25)>30,f'motor line {"STAYED ON" if r.at("v(xk1.st)",.25)>.5 else "CUT"}; LOCK_PERM max {r.mx("v(n_lock_perm)",.05,.12):.2f} V, lock coil {r.at("v(n_5v)",.105)-r.at("v(n_lock_d)",.105):.2f} V')
r=R('lk_lockkeyoff'); rep(B,'Key off, parking lock',r.at('v(xk1.st)',.25)<.5,f'LOCK_PERM {r.at("v(n_lock_perm)",.1):.2f} V, locked')
r=R('lk_locktilt'); rep(B,'Key on, U12 reports a tip-over + LOCK',r.at('v(xk1.st)',.29)<.5,f'LOCK_PERM {r.at("v(n_lock_perm)",.149):.2f} V; motor line cut')
r=R('lk_powerloss'); rep(B,'Board loses its 5 V supply while riding',r.at('v(xk1.st)',.29)>.5 and r.at('v(n_elock_out)',.29)>80,f'relay kept its position, output {r.at("v(n_elock_out)",.29):.1f} V')
r=R('lk_short'); d=r['v(n_key_f)']-r['v(%s)'%PD]; i=-r['i(Vk)']; e=r.integ((r['v(%s)'%PD])**2/100); eq=r.integ(d*np.clip(i,0,None),.1,.3); rep(B,'Pre-charge into a shorted output',r.mx('v(n_elock_sns)')<.2,f'current {r.mx("v(%s)"%PD)/100:.2f} A, R93 energy {e:.1f} J, Q13 {eq*1e3:.0f} mJ; duration {(lambda m: r.t[m][-1]-r.t[m][0])(r["v(%s)"%PD]>5)*1e3:.0f} ms; ELOCK_SNS {r.mx("v(n_elock_sns)"):.2f} V')
r=R('lk_nopre'); rep(B,'Pre-charge skipped (firmware fault)',None,f'relay contact peak current {-r.mn("i(Vk)",.1):.0f} A')
r=R('lk_dip'); rep(B,'Battery sags 72→30 V while riding + LOCK',r.at('v(xk1.st)',.29)>.5,f'LOCK_PERM max {r.mx("v(n_lock_perm)",.1,.12):.2f} V')
r=R('lk_dip20'); rep(B,'10 ms key contact dropout + LOCK at that moment',None,f'relay {"stayed set" if r.at("v(xk1.st)",.29)>.5 else "LOCKED"}; LOCK_PERM max {r.mx("v(n_lock_perm)",.05,.062):.2f} V')
r=R('lk_v5low'); rep(B,'Unlock with the 5 V rail at 4.4 V',r.at('v(xk1.st)',.29)>.5,f'coil {r.at("v(n_5v)",.137)-r.at("v(n_unlk_d)",.137):.2f} V (needs at least 3.75 V)')
r=R('lk_spike'); rep(B,'150 V, 1 ms spike on the key line',r.mx('v(n_key_f)')<150 and r.mx('v(n_key_sns)')<3.6 and r.mx('v(n_keyg)')<20,f'KEY_F {r.mx("v(n_key_f)"):.0f} V (Q13 limit 150 V), KEYG {r.mx("v(n_keyg)"):.1f} V, KEY_SNS {r.mx("v(n_key_sns)"):.2f} V, F3 current {-r.mn("i(Vk)",.09):.0f} A')
r=R('lk_surge'); rep(B,'180 V (10 ohm), 1 ms spike on the key line',r.mx('v(n_key_f)')<150,f'KEY_F {r.mx("v(n_key_f)"):.0f} V (Q13 limit 150 V)')
r=R('lk_prestuck'); rep(B,'False pre-charge trigger at key-on',r.mx('v(n_elock_out)')<5,f'output max {r.mx("v(n_elock_out)"):.2f} V')
json.dump(RES,open('res_lock.json','w',encoding='utf-8'),ensure_ascii=False)
