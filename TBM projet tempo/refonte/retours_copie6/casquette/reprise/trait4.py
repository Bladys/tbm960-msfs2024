import numpy as np, subprocess, sys; from PIL import Image
m=np.load("maille.npz"); z=np.load("essai.npz"); V=m["G_V"]; F=m["G_F"]; no=m["G_noir"]; A=m["G_A"]; n=len(F); t=A[F][:,:,0].mean(1)
def rend(garde,nom):
    g=np.ones(len(z["T"]),bool); g[:n]=garde; np.savez("reprise/tr.npz",**{k:z[k][g] for k in z.files})
    subprocess.run([sys.executable,"-X","utf8","-B","vues.py","reprise/tr_","neuf=reprise/tr.npz","taille=800x640","expo=2.4",nom+"=0.44,0.60,-3.14:0.525,0.46,-2.99:.12"],stdout=subprocess.DEVNULL); return np.asarray(Image.open("reprise/tr_%s.jpg"%nom)).astype(int)[320:345,175:200].min()
lo,hi=33.,64.5
print("complet",rend(np.ones(n,bool),"a"))
while hi-lo>1.3:
    mi=(lo+hi)/2; v=rend(~(no&(t>=lo)&(t<mi)),"a"); print(lo,hi,"sans la moitie basse ->",v,flush=True)
    if v>55: hi=mi
    else: lo=mi
q=no&(t>=lo-.7)&(t<hi+.7); print(lo,hi,[(A[f].round(1).tolist(),V[f].round(2).tolist()) for f in F[q]])
