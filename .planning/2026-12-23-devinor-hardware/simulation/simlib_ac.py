"""AC analysis and extra diode models for pages P11 to P15."""
from simlib import *
import simlib
simlib.DIO.update({'SMF5.0A':'DSMF5','SMF05CT1G':None})
AC={}
def acjob(name,body,spec,vec):
    JOBS[name]=vec; AC[name]=vec
    open(f'sim/{name}.cir','w').write(f"* {name}\n{MODELS}\n{body}\n.option gmin=1e-13 rshunt=1e12\n.control\nset wr_vecnames\nset wr_singlescale\nac {spec}\nwrdata {name}.dat {' '.join(vec)}\nquit\n.endc\n.end\n")
def acr(n):
    a=np.loadtxt(f'sim/{n}.dat',skiprows=1); k=(a.shape[1]-1)//2
    assert k==len(AC[n]),(n,a.shape); return a[:,0],{v:a[:,1+2*i]+1j*a[:,2+2*i] for i,v in enumerate(AC[n])}
db=lambda z:20*np.log10(np.abs(z)+1e-30)
