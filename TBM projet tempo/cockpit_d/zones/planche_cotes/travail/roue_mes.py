# roue_mes.py : logement du frein (photo E) et roue du train (photos E et 03e croisees)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("frein_mes.py",encoding="utf-8").read().split("t=np.linspace(0,2*np.pi,181)")[0])
pxE=px; t=np.linspace(0,2*np.pi,361)
rim=np.array([(75,440),(110,385),(160,350),(210,335),(260,345),(300,365)],float)+(250,350)
for z in (9.4,9.9):
    def res(w):
        C=pxE(np.c_[w[1]*np.cos(t),w[0]+w[1]*np.sin(t),np.full(361,z)]); return [np.hypot(*(C-r).T).min() for r in rim]
    s=least_squares(res,[1,11.5]); print("logement a z' %.1f : centre y' %.2f rayon %.2f ecarts px"%(z,*s.x),np.round(s.fun,1))
