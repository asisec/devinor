"""Pages P13 and P14: camera 5 V converter, port current limiters, service USB selection and back-feeding."""
from simlib_ac import *
import sys
SUB=r"""
* TPS563201 D-CAP2 buck: FB 0.768 V, 580 kHz, soft start 1 ms, valley limit 4.2 A, 95/57 mohm
.subckt TPS5632 gnd sw vin fb en bst params: vr=0.768 iocl=4.2
Ben ex 0 V = v(en)>(v(e)>0.5 ? 1.1 : 1.35) && v(vin)>(v(e)>0.5 ? 3.4 : 4.1) ? 1 : 0
Re ex e 1k
Ce e 0 1n
Ren en 0 1.5meg
Bss 0 ss I = v(e)>0.5 ? (v(ss)<1.2 ? 7.68u : 0) : -10m*v(ss)
Css ss 0 10n
Bct 0 ct I = v(q)>0.5 ? 10u*v(vin)*0.58/max(0.5,v(vo)) : -1m*v(ct)
Cct ct 0 10p
Rvo sw vo 100k
Cvo vo 0 1n
Btm 0 tm I = v(q)<0.5 ? (v(tm)<2 ? 45u : 0) : -1m*v(tm)
Ctm tm 0 10p
Rr1 sw r1 200k
Cr1 r1 0 25p
Rr2 r1 r2 1meg
Cr2 r2 0 20p
Bq qx 0 V = v(e)>0.5 ? (v(q)>0.5 ? (v(ct)>1 ? 0 : 1) : ((v(fb)+0.02*(v(r1)-v(r2))<min({vr},v(ss)) && v(tm)>1 && i(Vs)<{iocl}) ? 1 : 0)) : 0
Rq qx q 1k
Cq q 0 5p
S1 vin swi q 0 HS2
D1 0 swi DL5
Vs swi sw 0
Csw sw 0 100p
Rb bst sw 1meg
.model HS2 SW (vt=0.5 vh=0.05 ron=95m roff=20meg)
.model DL5 D (is=1e-9 n=0.05 rs=0.057)
.ends
* TPS2553 port switch: 85 mohm, limits to il ~2 us after a short
.subckt TPS2553 in gnd en ilim out params: il=0.87 ron=0.085 pk=12
Ben ex 0 V = v(en)>1.1 && v(in)>2.35 ? 1 : 0
Re ex on 1k
Ce on 0 1u
Bh 0 h I = v(il)>0.97*{il} ? (v(h)<1 ? 5u : 0) : -5u*v(h)
Ch h 0 10p
Blm lm 0 V = v(h)>0.5 ? {il} : {pk}
Rlm lm lf 1k
Clm lf 0 0.3n
Bil ix 0 V = v(on)*max(0,min(v(lf),(v(in)-v(out))/{ron}))
Rix ix il 100
Cix il 0 1n
Bo in out I = v(il)
Den out in DREV
.model DREV D(is=1e-15 rs=1meg)
.ends
"""
def fr(refs,ov={}):
    o=[]
    for r in refs.split():
        q=P[r]['pin']
        if r=='U29': o.append('XU29 '+' '.join(q[str(i)] for i in(1,2,3,4,5,6))+' TPS5632 '+ov.get(r,''))
        elif r in('U31','U32'): o.append(f'X{r} '+' '.join(q[str(i)] for i in(1,2,3,5,6))+' TPS2553 '+ov.get(r,''))
        else: o+=el(r,ov)
    return '\n'.join(o)
# Ceramic capacitance left under DC bias: 55% at 12 V, 75% at 5 V
CD={'C176':22e-6*.55,**{f'C{i}':22e-6*.75 for i in(174,179,180,181,185,187)}}
CAM='U29 L7 R147 R148 R146 C174 C175 C176 C177 C178 C179 C180 C181 C184'; PORT='U31 U32 R144 R145 R149 R150 C185 C186 C187 C188'
c5,v12,en=nn('CAM_5V'),nn('12V'),nn('CAM_PWR_EN')
def cam(n,load,end,envl='PWL(0 0 50u 0 51u 3.2)',ov={},ex='',v=12,ic=True,vec=(),step='40n',tm='25n'):
    job(n,SUB+fr(CAM,{**CD,**ov})+f"""
Vi vi 0 {v}
Ri vi {v12} 0.03
Cb {v12} 0 200u ic={v}
Ve ee 0 {envl}
Ree ee {en} 50
Il {c5} 0 {load}
Dl 0 {c5} DN4148
{ex}""",f'{step} {end} 0 {tm}',[f'v({c5})',f"v({nn('CAM_SW')})",'i(LL7)','i(Vi)',*vec],ic=ic,lin=True)
cam('cm_start','PWL(0 0 .5m 0 1.2m .7)',1.9e-3)
for t,o in (('min',{'L7':4.7e-6*.8}),('max',{'L7':4.7e-6*1.2,'R147':54.9e3*1.01,'R148':10e3*.99,'U29':'vr=0.787'})):
    cam('cm_step'+t,'PWL(0 .3 1.45m .3 1.455m 2.5 1.75m 2.5 1.755m .3)',2.1e-3,ov=o)
cam('cm_off','0',.6e-3,envl='0')
VP=[f"v({nn('CAM1_5V')})",f"v({nn('CAM2_5V')})"]
P5=SUB+fr(PORT,CD)
def port(n,ex,end,e1='PWL(0 0 .2m 0 .201m 3.2)',e2='0',lin='2.2',ic=False):
    # Averaged CAM_5V converter with a 4.2 A limit
    job(n,P5+f"""
{fr('C174 C179 C180 C181 C184',CD)}
Bs xs 0 V = max(0,min(4.2,(5-v({c5}))*30))
Rs xs xf 1k
Cs xf 0 20n
Bso 0 {c5} I = v(xf)
Il {c5} 0 PWL(0 0 .02m {lin})
V1 a1 0 {e1}
R1 a1 {nn('CAM1_EN')} 50
V2 a2 0 {e2}
R2 a2 {nn('CAM2_EN')} 50
{ex}""",f'1u {end} 0 .5u',[f'v({c5})',*VP],ic=ic)
D1=nn('CAM1_5V'); D2=nn('CAM2_5V')
port('cm_plug',f'Ccam {D1} 0 47u\nRcam {D1} 0 12',4e-3)
port('cm_short',f'Rcam2 {D2} 0 12\nSs {D1} 0 g 0 SKD\n.model SKD SW(vt=.5 vh=.1 ron=60m roff=100meg)\nVg g 0 PWL(0 0 3m 0 3.001m 1)\nRcam {D1} 0 12',5e-3,e2='PWL(0 0 .2m 0 .201m 3.2)')
for n,v in (('0','0'),('475','4.75'),('525','5.25')):
    job('cm_svc'+n,f"{block('R139 R140')}\nV1 {nn('SVC_VBUS')} 0 {v}\nIl {nn('SVC_SEL')} 0 1u",'1u 20u 0 1u',[f"v({nn('SVC_SEL')})"])
# Leakage into the unpowered module through its input protection diode
for r in ('1k','10k'):
    job('cm_back'+r,f"""{block('R142 R143')}
Vt {nn('CAM_MCU_TX')} 0 3.3
D1 {nn('CAM_RXD')} v3 DN4148
C1 v3 0 10u
Rl v3 0 {r}
Rrx {nn('CAM_MCU_RX')} 0 40k
Rtx {nn('CAM_TXD')} 0 1meg""",'20u 400m 0 200u',['v(v3)',f"v({nn('CAM_RXD')})",'i(Vt)'])
# TPS22919 GNSS switch with its ~2 ms controlled rise
job('cm_gnss',f"""{block('C151 C152 C150 R132')}
V3 v3 0 3.3
R3 v3 n_3v3 0.05
Ve e 0 PWL(0 0 .1m 0 .101m 3.2)
Re e {nn('GNSS_PWR_EN')} 50
XU24 n_3v3 {nn('GNSS_3V3')} {nn('GNSS_PWR_EN')} nf ILSW ron=0.09 il=1.5 ven=1 tr=700u rpd=800k
Rnf nf 0 1meg
Cm {nn('GNSS_3V3')} 0 10u
Rm {nn('GNSS_3V3')} 0 60""",'2u 8m 0 4u',['v(n_3v3)',f"v({nn('GNSS_3V3')})",'i(V3)'])
if __name__=='__main__':
    names=sys.argv[1:] or list(JOBS); go(names,to=80,par=7); B='P14 camera 5 V'; K='P14 camera port'; M='P13 module'
    r=R('cm_start'); k=f'v({c5})'; rep(B,'Start-up: overshoot and inductor peak current',r.mx(k)<5.25 and 4.85<r.avg(k,1.6e-3,1.9e-3)<5.15 and r.mx('i(LL7)')<4.2,f'{r.avg(k,1.6e-3,1.9e-3):.3f} V, max {r.mx(k):.2f} V, inductor peak {r.mx("i(LL7)"):.1f} A, peak from 12 V {-r.mn("i(Vi)",.06e-3):.2f} A')
    for t in('min','max'):
        r=R('cm_step'+t); a=(1.3e-3,1.44e-3); b=(1.6e-3,1.74e-3); sw=r[f"v({nn('CAM_SW')})"]; m=(r.t>b[0])&(r.t<b[1]); f=np.sum((sw[m][:-1]<6)&(sw[m][1:]>=6))/(b[1]-b[0])
        rep(B,f'0.3 → 2.5 → 0.3 A load steps ({ "inductor -20%" if t=="min" else "inductor +20%, resistor and reference at maximum" })',r.mn(k,1.4e-3)>4.75 and r.avg(k,*a)<5.3 and r.avg(k,*b)<5.3 and r.mx(k,1.4e-3)<5.5,f'{r.avg(k,*a):.2f} / {r.avg(k,*b):.2f} V, min {r.mn(k,1.4e-3):.2f}, max {r.mx(k,1.4e-3):.2f} V, ripple {(r.mx(k,*b)-r.mn(k,*b))*1e3:.0f} mV, {f/1e3:.0f} kHz, inductor peak {r.mx("i(LL7)",*b):.1f} A (saturates at 9 A)')
    r=R('cm_off'); rep(B,'Stays off until the STM32 is ready',r.mx(k)<.1,f'output {r.mx(k)*1e3:.0f} mV')
    r=R('cm_plug'); rep(K,'Switching a port on (22 + 47 µF camera) leaves the others unaffected',r.mn(k,.15e-3)>4.6 and r.at(VP[0],3.9e-3)>4.7,f'5 V rail min {r.mn(k,.15e-3):.2f} V, port {r.at(VP[0],3.9e-3):.2f} V, charged in {(r.cross(VP[0],4.5)-.2e-3)*1e3:.1f} ms')
    r=R('cm_short'); rep(K,'Camera 1 cable shorted: camera 2 and the module keep running',r.mn(k,2.9e-3)>4.4 and r.mn(VP[1],2.9e-3)>4.3,f'5 V rail min {r.mn(k,2.9e-3):.2f} V, camera 2 min {r.mn(VP[1],2.9e-3):.2f} V, 5 V rail after 1 ms {r.at(k,4.4e-3):.2f} V')
    s=f"v({nn('SVC_SEL')})"; z=[R('cm_svc'+n).at(s,15e-6) for n in('0','475','525')]; rep(M,'Automatic selection when the service USB is plugged in',z[0]<.5 and z[1]>1.6 and z[2]<3.6,f'no cable {z[0]*1e3:.0f} mV, plugged in {z[1]:.2f}–{z[2]:.2f} V')
    for q in('1k','10k'): r=R('cm_back'+q); rep(M,f'STM32 TX left high with the module off (module load {q})',None,f'module 3.3 V rail rises to {r.at("v(v3)",.39):.2f} V, current {abs(r.at("i(Vt)",.39))*1e3:.1f} mA')
    r=R('cm_gnss'); rep('P12 GNSS','3V3 dip when the GNSS supply turns on',r.mn('v(n_3v3)')>3.2,f'3V3 min {r.mn("v(n_3v3)"):.3f} V, peak current {-r.mn("i(V3)")*1e3:.0f} mA, GNSS {r.at("v("+nn("GNSS_3V3")+")",7.5e-3):.2f} V')
    json.dump(RES,open('res_camera.json','w',encoding='utf-8'),ensure_ascii=False)
