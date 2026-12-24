import numpy as np, itertools
f=np.logspace(1,5.2,900); s=2j*np.pi*f; L=4.7e-6; fsw=477e3; Rs=.015; RF=100e3
def loop(Vin,Vo,Io,Cp,Ep,Cc,R3,C4,C5,gea,kse):
    R=Vo/Io; D=1-Vin/(Vo+.45); d1=1-D
    Z=1/(2/R+1/(Ep+1/(s*Cp))+1/(.004+1/(s*Cc)))
    Sn=Vin/L*Rs; Se=kse*(.32/RF/(16*d1*6e-12)+.5e-6/6e-12)
    He=1/(1+s*((1+Se/Sn)*d1-.5)/fsw+(s/(np.pi*fsw))**2)
    T=d1/Rs*Z*(1-s*L/(R*d1**2))*He*gea*(1/(1/10e6+1/(R3+1/(s*C4))+s*C5))*1.229/Vo
    m=np.abs(T); ph=np.degrees(np.unwrap(np.angle(T))); 
    if ph[0]>0: ph-=360
    i=np.where((m[:-1]>1)&(m[1:]<=1))[0]
    if not len(i): return 0,0,0
    j=np.where(ph<=-180)[0]; return f[i[-1]],180+ph[i].min(),(-20*np.log10(m[j[0]]) if len(j) else 60)
C=list(itertools.product((2.9,3.6,5.4),(.05,.4,1.0,1.4),(150e-6,260e-6),(.02,.15,.5,3),(12e-6,30e-6),(300e-6,440e-6,560e-6),(.1,1)))
if __name__=='__main__':
    for R3,C4,C5 in [(3.3e3,100e-9,0),(3.3e3,100e-9,4.7e-9),(2e3,100e-9,0),(2e3,100e-9,10e-9),(1e3,470e-9,0),(1.5e3,470e-9,0),(1e3,470e-9,10e-9),(1e3,470e-9,4.7e-9),(1e3,1e-6,0),(1e3,1e-6,10e-9),(680,1e-6,0)]:
        r=[(loop(*c[:2][:1],9.2,c[1],c[2],c[3],c[4],R3,C4,C5,c[5],c[6]),c) for c in C]
        a=min(r,key=lambda x:x[0][1]); g=min(r,key=lambda x:x[0][2]); fc=[x[0][0] for x in r]
        print(f'R3 {R3:g} C4 {C4*1e9:g}n C5 {C5*1e9:g}n fc {min(fc):.0f}-{max(fc):.0f} | min phase margin {a[0][1]:.0f}° {a[1]} | min gain margin {g[0][2]:.1f} dB {g[1]}')
