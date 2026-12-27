from video_ar import *
import video_ar as V
def go(Rb0,sig,jaune=None,vr=False):
    v0=np.load("cam_ar.npy")
    if vr: v0=np.r_[v0,0.,0.]
    def r2(v):
        if vr:   # vrillage supplementaire du pied : dv0 deg a R 10 -> 0 a R 20 (lineaire), epaisseur kt au pied
            V.SEC=[]
            for r in RR:
                ex,inn=K.section(r,30); d=np.radians(v[8]*max(0,(20-r)/10)); c,s=np.cos(d),np.sin(d); M=np.array([[c,s],[-s,c]]); V.SEC.append((ex@M,inn@M))
        e=res(v[:8]); L=K.section(Rb0,30)[0][0]; q=proj(v[:7],monde(L[None],Rb0,v[7]))[0]; o=[(q-np.array([304.5,722]))/sig/42*1.0*10]
        if jaune: pass
        o=np.concatenate(o); extra=[v[8]/8,0*v[9]] if vr else []
        return np.r_[e,o,extra]
    g=least_squares(r2,v0,max_nfev=400,loss='soft_l1',f_scale=3); return g
if __name__=="__main__":
    for vr in (False,True):
        V.SEC=[V.sec(r) for r in RR]; g=go(23.2,.15,vr=vr); v=g.x; r=g.fun; np.save("cam_ar_%d.npy"%vr,v)
        print("\nvrillage libre" if vr else "\nmodele tel quel","f %.0f pos"%np.exp(v[0]),np.round(v[4:7],1),"calage %.1f"%v[7],np.round(v[8:],1),"cout %.1f"%g.cost); n=len(BA); m=len(BF); print("BA",np.round(r[:n],1)); print("BF",np.round(r[n:n+m],1)); print("vis bord bout",np.round(r[n+m:],1))
