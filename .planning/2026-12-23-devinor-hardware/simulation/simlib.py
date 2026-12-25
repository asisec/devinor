"""Build SPICE circuits from the EasyEDA netlist (nl.out), run them in the ngspice container and measure them."""
import json,re,subprocess,os,shutil,numpy as np
N=json.loads(json.load(open('nl.out',encoding='utf-8'))['value'])['components']
def val(s):
    s=(s or '').replace('µ','u').replace('μ','u').replace('Ω','').replace('F','').replace('H','').strip()
    m=re.match(r'([\d.]+)\s*([pnumkM]?)$',s); return float(m[1])*{'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'':1,'k':1e3,'M':1e6}[m[2]]
def nn(net): return '0' if net=='GND' else 'n_'+re.sub(r'\W','_',net.replace('$','x')).lower()
P={}
for c in N.values():
    p=c['props']; d=p['Designator']; v=p.get('Value') or p.get('Resistance') or p.get('Capacitance') or p.get('Inductance')
    P[d]={'mpn':p.get('Manufacturer Part'),'val':v,'pin':{k:nn(x['net']) if x.get('net') else f'nc_{d}_{k}'.lower() for k,x in c['pinInfoMap'].items()}}
def pin(a): r,k=a.split('.'); return P[r]['pin'][k]
MODELS=r"""
.model SQJ431 VDMOS(pchan vto=-3.0 kp=9 rd=0.13 rs=0.02 rg=3 cgs=4.2n cgdmax=1.2n cgdmin=0.16n a=0.5 cjo=0.3n is=1e-12 bv=200 rb=0.02)
.model BSC520 VDMOS(nchan vto=3.4 kp=45 rd=0.034 rs=0.004 rg=1.3 cgs=0.65n cgdmax=0.15n cgdmin=4p a=0.5 cjo=0.35n is=1e-11 bv=150 rb=0.01 tt=80n)
.model BSS131 VDMOS(nchan vto=1.5 kp=0.35 rd=6 rs=0.2 rg=10 cgs=58p cgdmax=15p cgdmin=2p a=0.5 cjo=10p is=1e-14 bv=240 rb=0.5)
.model N7002 VDMOS(nchan vto=1.8 kp=0.35 rd=1 rs=0.1 rg=10 cgs=25p cgdmax=10p cgdmin=2p a=0.5 cjo=15p is=1e-14 bv=60 rb=0.5)
.model AO3400 VDMOS(nchan vto=1.0 kp=28 rd=0.012 rs=0.003 rg=3 cgs=600p cgdmax=150p cgdmin=40p a=0.5 cjo=80p is=1e-12 bv=30 rb=0.02)
.model AO3401 VDMOS(pchan vto=-0.95 kp=14 rd=0.03 rs=0.005 rg=5 cgs=600p cgdmax=150p cgdmin=40p a=0.5 cjo=90p is=1e-12 bv=30 rb=0.02)
.model SI2325 VDMOS(pchan vto=-3.2 kp=1.6 rd=0.75 rs=0.05 rg=8 cgs=300p cgdmax=60p cgdmin=10p a=0.5 cjo=40p is=1e-13 bv=150 rb=0.1)
.model Q2907 PNP (is=650.6e-18 vaf=115.7 bf=232 ne=1.829 ise=54.81e-15 ikf=1.079 br=3.563 cjc=14.76p cje=19.82p tf=603.7p tr=111.3n rc=0.715)
.model DS5M D (is=5e-9 n=1.8 rs=0.02 cjo=60p bv=1000)
.model DZ12 D (is=1e-14 n=1.05 rs=0.5 cjo=80p bv=11.85 ibv=5m nbv=2 tt=50n)
.model DZ10 D (is=1e-14 n=1.05 rs=0.5 cjo=90p bv=9.95 ibv=5m nbv=2 tt=50n)
.model DSMDJ75 D (is=1e-12 n=1.2 rs=0.75 cjo=1.5n bv=87.7 ibv=1m)
.model DSMAJ90 D (is=1e-12 n=1.2 rs=12.8 cjo=65p bv=111 ibv=1m)
.model DSMAJ100 D (is=1e-12 n=1.2 rs=13 cjo=60p bv=117 ibv=1m)
.model DN4148 D (is=2.52e-9 n=1.752 rs=0.57 cjo=4p tt=20n bv=100)
.model DBAV99 D (is=2.5e-9 n=1.75 rs=0.7 cjo=1.5p tt=6n bv=100)
.model DB5819 D (is=3e-6 n=1.05 rs=0.08 cjo=110p bv=40)
.model DSS34 D (is=5e-6 n=1.05 rs=0.04 cjo=250p bv=40)
.model DSS5150 D (is=2e-6 n=1.05 rs=0.09 cjo=300p bv=170)
.model DSR D (is=1e-9 n=0.05 rs=1m)
.model SWI SW (vt=0.5 vh=0.1 ron=1 roff=100meg)
* ATL431LI: 15 mA max, ~3 us internal delay
.subckt ATL431 k ref a params: vr=2.5
Ge 0 x ref a 1
Vx x0 0 {vr}
Rx x 0 1
Rf x y 1k
Cf y 0 3n
Bk k a I = max(0,min(15m,0.4*(v(y)-v(x0))))*max(0,tanh((v(k,a)-0.9)/0.5)) + max(0,v(k,a))*1e-9
Ir ref a 30n
.ends
* Dual-coil latching relay: set coil 1+ 5-, reset coil 10+ 6-; contacts 3-4 and 8-7 when set, 3-2 and 8-9 when reset
.subckt TQ2SA p1 p2 p3 p4 p5 p6 p7 p8 p9 p10 params: st0=0
Rs1 p1 a1 178
Ls1 a1 p5 80m
Rr1 p10 a2 178
Lr1 a2 p6 80m
Bms 0 ms I = v(p1,p5) > 3.75 ? 1m : -1m
Cms ms 0 {1m*2m}
Dms1 ms mh DSR
Vmh mh 0 1.02
Dms2 0 ms DSR
Bmr 0 mr I = v(p10,p6) > 3.75 ? 1m : -1m
Cmr mr 0 {1m*2m}
Dmr1 mr mh DSR
Dmr2 0 mr DSR
Bst sx 0 V = v(ms)>1 ? 1 : (v(mr)>1 ? 0 : (v(st)>0.5 ? 1 : 0))
Rst sx st 1k
Cst st 0 10n ic={st0}
Bns ns 0 V = 1-v(st)
S1 p3 p4 st 0 CNT
S2 p8 p7 st 0 CNT
S3 p3 p2 ns 0 CNT
S4 p8 p9 ns 0 CNT
.model CNT SW (vt=0.7 vh=0.1 ron=0.05 roff=1g)
.ends
* LM5013 constant on-time buck, pin-compatible with the LM5164: 0.25 ohm switch, external diode, 3.5 ms soft start, peak limit 4.2 A (3.7 to 5 A), tON=RON/(2.5*VIN)
* The off time after a limit trip is not given as a formula in the data sheet; 0.07 us*VIN/(FB+0.2) is assumed
.subckt LM5013 vin en ron fb pg bst sw params: vr=1.2 ip=4.2
Vron ron 0 1
Ben enx 0 V = (v(en) > (v(e)>0.5 ? 1.4 : 1.5)) && (v(vin) > 5.7) ? 1 : 0
Ren enx e 1k
Cen e 0 1n
Bss 0 ss I = v(e)>0.5 ? (v(ss)<1.3 ? 10u : 0) : -0.01*v(ss)
Css ss 0 29n
Bct 0 ct I = v(q)>0.5 ? 0.025*v(vin)*abs(i(Vron)) : -1m*v(ct)
Cct ct 0 10p
Btm 0 tm I = v(q)<0.5 ? (v(tm)<2 ? (v(lt)>0.5 ? 143u*(max(0,v(fb))+0.2)/max(6,v(vin)) : 40u) : 0) : -1m*v(tm)
Ctm tm 0 10p
Bil ilx 0 V = i(Vs)>{ip} ? 1 : 0
Ril ilx il 1k
Cil il 0 5p
Blt 0 lt I = v(il)>0.5 ? 1m*(1-v(lt)) : ((v(q)<0.5 && v(tm)>1) ? -1m*v(lt) : 0)
Clt lt 0 10p
Bq qx 0 V = v(e)>0.5 ? (v(q)>0.5 ? ((v(ct)>1 || v(il)>0.5) ? 0 : 1) : ((v(fb)<min({vr},v(ss)) && v(tm)>1 && v(il)<0.5) ? 1 : 0)) : 0
Rq qx q 1k
Cq q 0 5p
S1 vin swi q 0 HS
.model HS SW (vt=0.5 vh=0.05 ron=0.25 roff=20meg)
Vs swi sw 0
Csw sw 0 150p
Rb bst sw 1meg
Bpg pgx 0 V = (v(e)>0.5 && v(fb) > (v(pgg)>0.5 ? 1.08 : 1.14)) ? 1 : 0
Rpg pgx pgg 1k
Cpg pgg 0 1n
Bpd npg 0 V = 1-v(pgg)
Spg pg 0 npg 0 PGS
.model PGS SW (vt=0.5 vh=0.1 ron=30 roff=100meg)
Iq vin 0 12u
.ends
* LM5146 voltage-mode controller: FB 0.8 V, GBW 6.5 MHz, ramp VIN/15, SS 10 uA, ILIM 200 uA, EN 1.2 V, VCC 7.5 V
.subckt LM5146 en ss comp fb ilim pg lo vcc bst ho sw vin params: T=5u vr=0.8 e0=0
Bvcc vin vcc I = v(vcc)<7.5 && v(en)>0.4 ? min(50m,0.3*(7.5-v(vcc))) : 0
Ben enx 0 V = v(en)>1.2 && v(vcc)>(v(e)>0.5 ? 4.67 : 4.93) ? 1 : 0
Ren enx e 1k
Cen e 0 1n ic={e0}
Bss 0 ss I = v(e)>0.5 ? (v(ss)<1 ? 10u : 0) : -v(ss)/11
Bea 0 x I = 1m*(min({vr},v(ss))-v(fb)) - (v(x)>5 ? (v(x)-5)*10m : 0) + (v(x)<0.1 ? (0.1-v(x))*10m : 0)
Rx x 0 50meg
Cx x 0 24.5p ic={1.1*e0}
Bco cx 0 V = v(x)
Rco cx comp 20
Vclk clk 0 PULSE(0 1 1u 5n 5n 100n {T})
Vsaw saw 0 PULSE(0 1 1u {T-20n} 10n 5n {T})
Bil 0 ilim I = v(lod)>0.5 ? 200u : 0
Bsk 0 sk I = v(clk)<0.5 ? 1m*((v(lod)>0.5 && v(ilim)<0 ? 1 : 0)-v(sk)) : 0
Csk sk 0 20p
Brs r 0 V = (v(saw)*v(vin)/15+0.3 > v(comp) || v(saw)>0.95 || v(e)<0.5) ? 1 : 0
Bst s 0 V = (v(clk)>0.5 && v(sk)<0.5 && v(comp)>0.32 && v(r)<0.5) ? 1 : 0
Bq 0 q I = v(r)>0.5 ? -1m*v(q) : (v(s)>0.5 ? 1m*(1-v(q)) : 0)
Cq q 0 4p
Rqd q qdx 1k
Eqd qdb 0 q 0 1
Rqe qdb qd 1k
Cqd qd 0 20p
Rqx qdx 0 1g
Bh hd 0 V = v(q)>0.5 && v(qd)>0.5 ? 1 : 0
Blr lr 0 V = (v(e)<0.5 || v(q)>0.3 || v(qd)>0.3 || v(sw)>0.0005) ? 1 : 0
Bls ls 0 V = (v(lr)<0.5 && v(sw)<-0.15) ? 1 : 0
Blo 0 lod I = v(lr)>0.5 ? -1m*v(lod) : (v(ls)>0.5 ? 1m*(1-v(lod)) : 0)
Cl lod 0 10p
Bhn hdn 0 V = 1-v(hd)
Bln ldn 0 V = 1-v(lod)
Sh1 bst ho hd 0 G15
Sh2 ho sw hdn 0 G09
Sl1 vcc lo lod 0 G15
Sl2 lo 0 ldn 0 G09
.model G15 SW (vt=0.5 vh=0.1 ron=2.5 roff=10meg)
.model G09 SW (vt=0.5 vh=0.1 ron=1.8 roff=10meg)
Db vcc bst DBST
.model DBST D (is=1e-12 n=1.2 rs=2 cjo=20p bv=120)
Bpg pgx 0 V = v(e)>0.5 && v(fb)>(v(pgg)>0.5 ? 0.736 : 0.752) && v(fb)<0.864 ? 1 : 0
Rpg pgx pgg 25k
Cpg pgg 0 1n
Bpd npg 0 V = 1-v(pgg)
Spg pg 0 npg 0 PGS2
.model PGS2 SW (vt=0.5 vh=0.1 ron=50 roff=100meg)
Iq vin 0 2m
.ends
* The models below are averaged, for system tests
* Buck: target v0, current limit il, soft start tss
.subckt BUCKAVG vin en out params: v0=5 il=1.4 tss=3m ven=1.5 veh=0.1 eta=0.85 vmin=6 rl=30m
Ben ex 0 V = v(en)>(v(e)>0.5 ? {ven}-{veh} : {ven}) && v(vin)>{vmin} ? 1 : 0
Re ex e 1k
Ce e 0 10n
Bss 0 ss I = v(e)>0.5 ? (v(ss)<1 ? 1u : 0) : -1m*v(ss)
Css ss 0 {1u*tss}
Bio ix 0 V = v(e)*max(0,min({il},({v0}*min(1,v(ss))-v(out))/{rl}))
Rio ix io 100
Cio io 0 10n
Bo 0 out I = v(io)
Bi vin 0 I = v(io)*v(out)/({eta}*max(5,v(vin)))
.ends
* TPS63020 buck-boost
.subckt BBAVG vin en fb out pg
Ben ex 0 V = v(en)>(v(e)>0.5 ? 0.5 : 1.1) && v(vin)>(v(e)>0.5 ? 1.5 : 1.8) ? 1 : 0
Re ex e 1k
Ce e 0 10n
Bss 0 ss I = v(e)>0.5 ? (v(ss)<0.5 ? 1u : 0) : -1m*v(ss)
Css ss 0 2n
Bint 0 x I = v(e)>0.5 ? 2m*(v(ss)-v(fb)) - 1m*max(0,v(x)-0.5) - 1m*min(0,v(x)+0.5) : -1m*v(x)
Cx x 0 100n
Bio ix 0 V = v(e)>0.5 ? max(0,min(min(3.6,3.4*v(vin)/max(1,v(out))),v(x)+120*(v(ss)-v(fb)))) : 0
Rio ix io 100
Cio io 0 10n
Bo 0 out I = v(io)
Bi vin 0 I = v(io)*v(out)/(0.9*max(1.4,v(vin)))
Bpg px 0 V = v(e)>0.5 && v(fb)>0.46 ? 1 : 0
Rp px pq 1k
Cp pq 0 10n
Bn pn 0 V = 1-v(pq)
Spg pg 0 pn 0 PGSB
.model PGSB SW (vt=0.5 vh=0.1 ron=100 roff=1g)
.ends
* TPS2121 power mux
.subckt MUXAVG in1 in2 cp2 pr1 out st params: il=3.5
Bg1 g1 0 V = max(0,min(1,(v(in1)-2.7)*50))
Bg2 g2 0 V = max(0,min(1,(v(in2)-2.7)*50))
.func stp(x) {max(0,min(1,0.5+300*x))}
Bcp cph 0 V = stp(v(cp2)-1.05)
Bs sx 0 V = v(g1)*(1-v(g2)*(1-(v(cph)*stp(v(pr1)-v(cp2)+0.04*v(h)-0.02) + (1-v(cph))*max(stp(v(pr1)-1.05),stp(v(in1)-v(in2)-0.1)))))
Rs sx s 1k
Cs s 0 5n
Vone one 0 1
Shh one hx s 0 HSW
.model HSW SW (vt=0.5 vh=0.3 ron=1 roff=1g)
Rhx hx 0 1k
Rhy hx h 1k
Chh h 0 0.3n
Bss 0 ss I = v(g1)+v(g2)>0.5 ? (v(ss)<25 ? 1u : 0) : -1m*v(ss)
Css ss 0 1n
B1 in1 out I = max(0,min(1,(v(h)-0.6)*4))*v(g1)*max(0,min({il},(min(v(in1),v(ss))-v(out))/0.06))
B2 in2 out I = max(0,min(1,(0.4-v(h))*4))*v(g2)*max(0,min({il},(min(v(in2),v(ss))-v(out))/0.06))
Bst nst 0 V = 1-v(h)
Sst st 0 nst 0 PGSC
.model PGSC SW (vt=0.5 vh=0.1 ron=60 roff=1g)
Iq1 in1 0 20u
Iq2 out 0 250u
.ends
* TPS3839G33 reset: 3.08 V, 31 mV hysteresis, 200 ms
.subckt SUP vdd rst params: td=200m
Bc cx 0 V = v(vdd)>(v(c)>0.5 ? 3.08 : 3.111) ? 1 : 0
Rc cx c 1k
Cc c 0 20n
Bt 0 t I = v(c)>0.5 ? (v(t)<1.2 ? 1u : 0) : -1m*v(t)
Ct t 0 {1u*td}
Bo o 0 V = v(t)>1 ? v(vdd) : 0
Ro o rst 1k
.ends
* BQ24650 charger
.subckt CHGAVG chgin vcc mpp ts vref fb srn srp ph stat1
Bvr vr0 0 V = v(vcc)>3.85 ? 3.3 : 0
Rvr vr0 vref 5
Bon ox 0 V = v(vcc)>4.35 && v(vcc)>v(srn)+0.1 && v(mpp)>0.175 && v(ts)<(v(on)>0.5 ? 0.735 : 0.731)*v(vref) && v(ts)>(v(on)>0.5 ? 0.45 : 0.475)*v(vref) && v(fb)<2.18 ? 1 : 0
Ro ox on 1k
Co on 0 100n
Bis is 0 V = v(fb)<1.55 ? 4m : 40m
Ber er 0 V = min(min((v(is)-(v(srp)-v(srn)))*50,(2.1-v(fb))*4),(v(mpp)-1.2)*8)
Bd 0 d I = v(on)>0.5 ? 20u*max(-1,min(1,v(er)))*((v(d)>0.97 && v(er)>0) || (v(d)<0.02 && v(er)<0) ? 0 : 1) : -1m*(v(d)-min(1,v(srp)/max(1,v(chgin))))
Cd d 0 20n
Bph px 0 V = v(d)*v(chgin)
Sph px ph2 on 0 SPH
Vph ph2 ph3 0
Dph ph3 ph DSR
Dfw 0 ph DLS2
.model DLS2 D (is=1e-9 n=0.05 rs=0.03)
.model SPH SW (vt=0.5 vh=0.1 ron=60m roff=100meg)
Bin chgin 0 I = v(d)*i(Vph)
.ends
* Current-limited high-side switch
.subckt ILSW in out en flt params: ron=0.085 il=0.52 ven=1.1 tdf=7.5m tr=20u rpd=500k
Rpd en 0 {rpd}
Bon ox 0 V = v(en)>{ven} && v(in)>2.4 ? 1 : 0
Ro ox on 1k
Co on 0 {tr/1k}
Bl lx 0 V = v(on)*max(-10,min({il},(v(in)-v(out))/{ron}))
Rl lx l 1k
Cl l 0 5p
Bs in out I = v(l)
Bf fx 0 V = v(on)>0.9 && v(l)>0.97*{il} ? 1 : 0
Rf fx f 1k
Cf f 0 {tdf/1k/0.7}
Sf flt 0 f 0 PGSF
.model PGSF SW (vt=0.5 vh=0.02 ron=60 roff=1g)
.ends
"""
FET={'SQJ431EP-T1_GE3':('SQJ431',(5,4,1)),'BSC520N15NS3G':('BSC520',(5,4,1)),'BSS131H6327':('BSS131',(3,1,2)),'2N7002':('N7002',(3,1,2)),'AO3400A':('AO3400',(3,1,2)),'AO3401A':('AO3401',(3,1,2)),'SI2325DS-T1-GE3':('SI2325',(3,1,2))}
DIO={'S5MC':'DS5M','BZT52C12':'DZ12','BZT52C10':'DZ10','5.0SMDJ75A/TR13':'DSMDJ75','SMAJ100A':'DSMAJ100','SMAJ90A':'DSMAJ90','1N4148W':'DN4148','B5819W SL':'DB5819','SS34':'DSS34','SS5150B':'DSS5150'}
USED=set()
# Track resistance from the finished PCB (0.5 oz inner copper), ohm; used only when PCB_R is set
PCB={'F2':0.023,'L1':0.037,'L2':0.014,'U7':{'10':0.021}} if os.environ.get('PCB_R') else {}
def el(ref,ov={},dc=None):
    """Return the SPICE lines of a part; ov overrides values for tolerance and fault cases."""
    p=P[ref]; q=p['pin']; k=re.sub(r'\d','',ref); m=p['mpn']; USED.add(ref); f=ov.get(ref)
    if k=='R': return [f"R{ref} {q['1']} {q['2']} {f or val(p['val'])}"]
    if k=='C':
        ic=0
        if isinstance(f,tuple): f,ic=f
        c=f or val(p['val']); return [f"C{ref} {q['1']} {q['2']}_{ref} {c} ic={ic}",f"RE{ref} {q['2']}_{ref} {q['2']} {0.25 if c>=20e-6 and 'V' in (m or '')[:2] else 0.01}"]
    if k=='L': return [f"L{ref} {q['1']} {q['2']}_{ref} {f or val(p['val'])}",f"RE{ref} {q['2']}_{ref} {q['2']} {0.05+PCB.get(ref,0)}"]
    if k=='FB': return [f"R{ref} {q['1']} {q['2']} 0.15"]
    if k=='F': return [f"R{ref} {q['1']} {q['2']} {0.03+PCB.get(ref,0)}"]
    if k=='Q':
        if m.startswith('MMBT2907'): return [f"Q{ref} {q['3']} {q['1']} {q['2']} Q2907"]
        mod,o=FET[m]; return [f"M{ref} {q[str(o[0])]} {q[str(o[1])]} {q[str(o[2])]} {mod}"]
    if k=='D':
        if m.startswith('BAV99'): return [f"D{ref}a {q['1']} {q['3']} DBAV99",f"D{ref}b {q['3']} {q['2']} DBAV99"]
        return [f"D{ref} {q['2']} {q['1']} {DIO[m]}"]
    if ref=='U1': return [f"XU1 {q['1']} {q['2']} {q['3']} ATL431 vr={f or 2.5}"]
    if ref=='K1': return ["XK1 "+' '.join(q[str(i)] for i in range(1,11))+f" TQ2SA st0={f or 0}"]
    if ref=='U2': return ['XU2 '+' '.join(q[i] for i in '2 3 4 5 6 7 8'.split())+(f' LM5013 ip={f[1]}' if isinstance(f,tuple) else f' LM5013 vr={f or 1.2}')]
    if ref=='U3': return ['XU3 '+' '.join(q[i] for i in '1 3 4 5 11 10 13 14 17 18 19 20'.split())+f' LM5146 T={val(P["R29"]["val"])/1e10} vr={(f or 0.8) if not isinstance(f,tuple) else 0.8} e0={1 if isinstance(f,tuple) else 0}','RRT '+q['2']+' 0 1k']
    if ref=='U4': return ['XU4 n_chg_in '+' '.join(q[i] for i in '1 2 4 6 8 9 10 14 3'.split())+' CHGAVG']
    if ref=='U5': return ['XU5 '+' '.join(q[i] for i in '7 2 3 6 1 9'.split())+' MUXAVG','R5a '+q['8']+' '+q['1']+' 1m','R5b '+q['10']+' 0 1k','R5c '+q['11']+' 0 1meg']
    if ref in('U6','U7'): return [f'X{ref} '+' '.join('pcb_'+ref+'_'+i if i in PCB.get(ref,{}) else q[i] for i in '10 12 3 4 14'.split())+' BBAVG',f'R{ref}a '+q['1']+' '+q['10']+' 1m']+[f'Rp{ref}{i} pcb_{ref}_{i} {q[i]} {v}' for i,v in PCB.get(ref,{}).items()]
    if ref=='U8': return ['XU8 '+q['3']+' '+q['2']+f' SUP td={f or 0.2}']
    if ref in('U17','U18'): return [f'X{ref} '+' '.join(q[i] for i in '8 5 3 14'.split())+' ILSW ron=0.08 il=1.9 ven=1.6 tdf=100u rpd=175k']
    if ref=='U19': return ['XU19 '+' '.join(q[i] for i in '1 6 3 4'.split())+' ILSW ron=0.085 il=0.52 ven=1.0']
    raise KeyError(ref)
def block(refs,ov={}): return '\n'.join(l for r in refs.split() for l in el(r,ov))
def rng(k,a,b): return ' '.join(f'{k}{i}' for i in range(a,b+1))
JOBS={}
def job(name,body,tran,vec,opt='',ic=False,lin=False,rel='2e-3'):
    vs=' '.join(vec); JOBS[name]=vec
    open(f'sim/{name}.cir','w').write(f"* {name}\n{MODELS}\n{body}\n.option method=gear reltol={rel} abstol=1e-10 vntol=1e-5 itl4=60 gmin=1e-13 rshunt=1e12 {opt}\n.control\nsave {vs}\ntran {tran}{' uic' if ic else ''}\nrusage time totiter accept rejected\nset wr_vecnames\nset wr_singlescale{chr(10)+'linearize '+vs if lin else ''}\nwrdata {name}.dat {vs}\nquit\n.endc\n.end\n")
def go(names=None,to=50,par=2):
    names=list(names or JOBS); g=os.getpid(); open(f'sim/list{g}.txt','w',newline='\n').write('\n'.join(names)+'\n')
    for n in names:
        if os.path.exists(f'sim/{n}.dat'): os.remove(f'sim/{n}.dat')
    open(f'sim/run{g}.sh','w',newline='\n').write(f"cd /w; xargs -P {par} -I@ sh -c 'ulimit -v 420000; timeout {to} ngspice -b @.cir > @.log 2>&1' < list{g}.txt\n")
    subprocess.run([shutil.which('docker') or 'docker','exec','devinor-ngspice','sh',f'/w/run{g}.sh'],capture_output=True)
class R:
    def __init__(s,n):
        s.n=n; f=f'sim/{n}.dat'
        if not os.path.exists(f): raise RuntimeError(n+': '+'; '.join([l for l in open(f'sim/{n}.log',errors='replace').read().splitlines() if re.search('error|abort|singular|too small|fatal|warning: v',l,re.I)][:4]))
        a=np.loadtxt(f,skiprows=1); s.t=a[:,0];
        te=val(re.search(r'tran \S+ (\S+)',open(f'sim/{n}.cir').read())[1]) if n!='dbg' else 0
        if n!='dbg' and (s.t[-1]<.99*te or 'aborted' in open(f'sim/{n}.log',errors='replace').read()): print('  !! INCOMPLETE',n,s.t[-1],te)
        s.v={k:a[:,i+1] for i,k in enumerate(JOBS[n])}
    def __getitem__(s,k): return s.v[k]
    def at(s,k,t): return float(np.interp(t,s.t,s.v[k]))
    def mx(s,k,a=0,b=9e9): m=(s.t>=a)&(s.t<=b); return float(s.v[k][m].max())
    def mn(s,k,a=0,b=9e9): m=(s.t>=a)&(s.t<=b); return float(s.v[k][m].min()) if m.any() else float("nan")
    def avg(s,k,a,b): m=(s.t>=a)&(s.t<=b); return float(np.trapezoid(s.v[k][m],s.t[m])/(s.t[m][-1]-s.t[m][0]))
    def integ(s,y,a=0,b=9e9): m=(s.t>=a)&(s.t<=b); return float(np.trapezoid(y[m],s.t[m]))
    def cross(s,k,lv,a=0,up=True):
        x=s.v[k]; m=(s.t[1:]>=a)&((x[:-1]<lv)&(x[1:]>=lv) if up else (x[:-1]>lv)&(x[1:]<=lv)); i=np.where(m)[0]; return float(s.t[i[0]+1]) if len(i) else None
RES=[]
def rep(block,test,ok,txt):
    ok=None if ok is None else bool(ok); RES.append((block,test,ok,txt)); print(('PASS ' if ok is True else 'FAIL ' if ok is False else 'INFO '),block,'|',test,'|',txt,flush=True)
