import itertools
from concurrent.futures import ProcessPoolExecutor
from comp import loop
from boostcyc import cases
def CC(k): return list(itertools.product((2.9,5.4),(.05,.4,1.4),(150e-6*k,260e-6*k),(.015/k,.09/k),(12e-6,30e-6),(240e-6,440e-6),(.7,1.3)))
COR=[(k,.38,30e-6,vb,il) for k in(.7,1.3) for vb,il in((3.7,5.25),(5.4,7.75))]+[(1.,.29,42e-6,4.0,6.6)]
def one(z):
    c,k=z; q=[loop(x[0],9.0,x[1],x[2],x[3],x[4],*c,x[5],x[6]) for x in CC(k)]; pm=min(x[1] for x in q); gm=min(x[2] for x in q)
    rr=[cases((*c,*h,220e-6*k)) for h in COR]; w,t=rr[:-1],rr[-1]
    return z,pm,gm,max(x['start_max'] for x in w),min(x['load_min'] for x in w),max(x['release_max'] for x in w),min(x['cut_min'] for x in w),t['load_min'],t['cut_min']
G=[(1300,470e-9,10e-9),(2400,220e-9,2.2e-9),(2400,100e-9,1e-9),(3300,68e-9,1e-9),(3300,100e-9,1e-9),(4300,100e-9,1e-9),(4300,68e-9,1e-9),(4300,47e-9,1e-9),(5600,68e-9,1e-9),(5600,47e-9,1e-9),(5600,47e-9,.47e-9),(6800,47e-9,1e-9)]
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:
        for z,pm,gm,start,load,release,cut,load_typ,cut_typ in ex.map(one,[(c,k) for k in(1,2) for c in G]):
            c,k=z; print(f'{220*k} µF R {c[0]} C {c[1]*1e9:.0f}n/{c[2]*1e9:.1f}n | phase {pm:.0f}° gain {gm:.0f} dB | start-up ≤{start:.1f} | 6 W: worst {load:.2f} typical {load_typ:.2f} | load release ≤{release:.1f} | battery cut: worst {cut:.2f} typical {cut_typ:.2f}')
