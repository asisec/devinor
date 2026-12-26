"""Handlebar board, page H3: NFC transmitter with the chosen coil (TE L000643-01). Limits from NXP AN13219 rev. 1.6 and the PN7160 data sheet."""
import random
from simlib import *
import sim_margin as MG
JOBS.clear(); F=13.56e6; B='H3 NFC reader with the chosen coil'; C={}
TE=(.9e-6,.8,6.3e-12); AM=(1.1e-6,1.3,2e-12)      # inductance, resistance, own capacitance (TE: from the 67 MHz self-resonance)
WIRE=(31e-9,3e-12)                                # 50 mm twisted pair
PART=dict(L=160e-9,C0=330e-12,C1=82e-12,C2=180e-12,RQ=2.2)
VEC=['i(Vdd)','i(La)','i(Lw)','v(m1)']
def case(n,title,coil,wire=WIRE,vdd=3.3):
    (L,R,Ca),(Lw,Cw),p,T=coil,wire,PART,1/F; C[n]=(title,vdd)
    b=[f'Vdd vd 0 {vdd}',f'Vp cp 0 PULSE(0 1 0 1n 1n {T/2-1e-9} {T})',f'Vn cn 0 PULSE(1 0 0 1n 1n {T/2-1e-9} {T})','.model drv sw(vt=.5 vh=.05 ron=.9 roff=1meg)',
       f'Cw a1 a2 {Cw}',f'Lw a1 w1 {Lw}',f'Ca w1 a2 {Ca}',f'La w1 w2 {L}',f'Ra w2 a2 {R}']
    for i,hi,lo in ((1,'cp','cn'),(2,'cn','cp')):  # L2/L3, C24/C25, C26/C27, C28/C29, R17/R18, R19/R20, C30/C31
        b+=[f'Sh{i} vd t{i} {hi} 0 drv',f'Sl{i} t{i} 0 {lo} 0 drv',f'L{i} t{i} x{i} {p["L"]}',f'Rl{i} x{i} e{i} {2*np.pi*F*p["L"]/30:.3f}',f'C0{i} e{i} 0 {p["C0"]}',f'C1{i} e{i} m{i} {p["C1"]}',f'C2{i} m{i} 0 {p["C2"]}',
            f'Rq{i} m{i} a{i} {p["RQ"]}',f'Rr{i} e{i} r{i} 2.2k',f'Cr{i} r{i} rx{i} 1n',f'Ri{i} rx{i} 0 10k',f'Rg{i} a{i} 0 1meg']
    job(n,'\n'.join(b),'1n 12u 8u 1n',VEC,rel='1e-4')
def current(coil,wire,vdd,p=PART):                # the same circuit solved by hand for one frequency: supply, coil and R17 current
    w=2j*np.pi*F; L,R,Ca=coil; zl=(R+w*(L+wire[0]))/2; za=1/(1/zl+w*2*(Ca+wire[1])); z3=za+p['RQ']; z2=1/(1/z3+w*p['C2']); z1=z2+1/(w*p['C1'])
    z0=1/(1/z1+w*p['C0']+1/2200); zi=z0+w*p['L']+abs(w)*p['L']/30+.9; i=2/np.pi*vdd/zi
    q=abs(i*z0/z1*z2/z3); return abs(i)**2*zi.real/vdd,q*abs(za/zl),q
def spread(vdd,n=3000):                           # part tolerance 5 %, coil 5 %, housing -8..+3 %, wire 30-90 mm
    random.seed(1); u=lambda t:1+random.uniform(-t,t)
    return np.array([current((TE[0]*u(.05)*random.uniform(.92,1.03),TE[1]*random.uniform(1,1.8),TE[2]*u(.3)),(random.uniform(20e-9,55e-9),random.uniform(2e-12,6e-12)),vdd,{k:v*u(.05) for k,v in PART.items()}) for _ in range(n)])
def handlebar(v,nfc,ble=189,disp=52): return 3.3*(ble+disp+20+55+15+10)/.9/v+nfc+15   # mA from VHMI; ble 189 = +9 dBm, 131 = 0 dBm
case('nf_33','3.3 V, 50 mm wire',TE); case('nf_27','2.7 V, 50 mm wire',TE,vdd=2.7)
case('nf_metal','3.3 V, metal near the coil (-8 % inductance, more loss)',(TE[0]*.92,1.4,TE[2]))
case('nf_wire','3.3 V, wire 150 mm instead of 50 mm',TE,(95e-9,9e-12)); case('nf_back','3.3 V, second choice Amphenol ST0812-11-N03-A',AM)
MG.HMI['nfc']=(1.25,.182); MAIN={'nf_m1':'LTE+20%','nf_m2':'GSM call'}   # largest transmitter current below plus 15 mA for the chip
for n,l in MAIN.items(): MG.case(n,l,'nfc',2.4)
if __name__=='__main__':
    go([*C,*MAIN],to=55); RES.clear()
    for n,(t,v) in C.items():
        r=R(n); a=9e-6; i=-r.avg('i(Vdd)',a,12e-6)*1e3; k=r.mx('i(La)',a)*1e3; q=r.mx('i(Lw)',a); vc=r.mx('v(m1)',a)
        rep(B,t,i<250 and vc<50,f'transmitter {i:.0f} mA (limit 250 mA), coil {k:.0f} mA peak, C28 {vc:.0f} V peak (part 50 V), R17 {q**2/2*PART["RQ"]*1e3:.0f} mW')
    M={v:spread(v)*1e3 for v in (3.3,2.7)}
    for v,m in M.items(): rep(B,f'{v} V, 3000 boards with random part, coil and housing tolerances',m[:,0].max()<250,f'transmitter {m[:,0].min():.0f}..{m[:,0].max():.0f} mA, half of the boards above {np.median(m[:,0]):.0f} mA; coil {m[:,1].min():.0f}..{m[:,1].max():.0f} mA peak')
    w={v:m[:,0].max() for v,m in M.items()}
    for v,t,i in ((5,'transmitter 3.3 V, Bluetooth +9 dBm, display on',handlebar(5,w[3.3])),(4.5,'transmitter 3.3 V, Bluetooth +9 dBm, display on',handlebar(4.5,w[3.3])),
                  (4.49,'transmitter 2.7 V, Bluetooth +9 dBm, display off',handlebar(4.49,w[2.7],disp=0)),(3.6,'transmitter 2.7 V, Bluetooth +9 dBm, display off',handlebar(3.6,w[2.7],disp=0)),(3.1,'transmitter 2.7 V, Bluetooth 0 dBm, display off',handlebar(3.1,w[2.7],131,0))):
        rep(B,f'Handlebar current at {v} V supply, {t}',i<470,f'{i:.0f} mA (limiter on the main board: at least 470 mA)')
    for n,l in MAIN.items():
        r=R(n); lo=lambda k:r.mn(f'v(n_{k})',.09); rep(B,f'Main board with this NFC current, {l}, weakest 5 V chip, no backup pack',lo('3v3')>3.2 and lo('3v8')>3.4 and lo('vhmi')>4.5,f'3V3 min {lo("3v3"):.2f} V, 3V8 min {lo("3v8"):.2f} V, handlebar supply min {lo("vhmi"):.2f} V')
    p=(np.median(M[3.3][:,2])/1e3)**2/2*2.2*1e3; q=(M[3.3][:,2].max()/1e3)**2/2*2.2*1e3
    rep(B,'R17 and R18 (333 mW), transmitter always on at 3.3 V',q<333,f'{p:.0f} mW typical, {q:.0f} mW worst')
    json.dump(RES,open('res_nfc.json','w',encoding='utf-8'),ensure_ascii=False)
