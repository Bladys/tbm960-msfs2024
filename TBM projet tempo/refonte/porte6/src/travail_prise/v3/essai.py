# essai rapide d'un jeu de reglages : coupe, saillie, inclinaison, creux vu ou non depuis chaque oeil
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/vues.py").read().split('if __name__')[0])
import pieces6_prise as PR, math
def regle(**k):
    for a,b in k.items(): assert hasattr(PR,a),a; setattr(PR,a,b)
    PR.FONDU=(PR.XC+PR.BAS[0]-2,0,0,PR.XC+PR.HAUT_[1]+2); PR.R0=PR.LARG/2+PR.R_BORD/2
    o=PR._M.get("ord"); PR._M.clear(); 
    if o: PR._M["ord"]=o
def tableau(verb=True,eyes=None):
    c=PR.coupe(); Cc,H=c["C"],c["nu"]; s=np.sqrt(((Cc[:,None]-H[None,::8])**2).sum(2)).min(1); out={}
    out["saillie normale"]=float(s.max()); out["w bord"]=float(Cc[:,0].max()); out["z bord"]=float(Cc[Cc[:,0].argmax(),1]); out["w glace"]=float(c["w1"]); out["L3"]=round(float(c["p"][0]),1); out["angle fin"]=round(float(np.degrees(c["p"][2])),1); out["l,g"]=[round(float(c["p"][i]),1) for i in (1,3)]
    X=np.arange(PR.FONDU[0],PR.FONDU[3]+.1,2.0); vv=np.linspace(0,4,161); P=PR.surface(np.repeat(X,161),np.tile(vv,len(X))).reshape(len(X),161,3); T=PR._lit(X); r0,rW,rM=PR._repere(T)
    w=((P-r0[:,None])*rW[:,None]).sum(2)*IN; z=-((P-r0[:,None])*rM[:,None]).sum(2)*IN; zg=np.arange(0,56,.5); Wg=np.stack([np.interp(zg,zz,ww,right=np.nan) for zz,ww in zip(z,w)])
    from scipy.ndimage import map_coordinates
    Wg=np.where(np.isnan(Wg),-99,Wg)
    # ouverture
    n=25; a=np.linspace(-1,1,61); b=np.linspace(-1,1,n); A,B_=np.meshgrid(a,b,indexing="ij"); hl=PR.LONG/2; hr=PR.LARG/2; cc=hl-hr; x_=A*hl; ok=np.hypot(np.maximum(abs(x_)-cc,0),B_*hr)<=hr; ab=np.stack([x_[ok],B_[ok]*hr+PR.B0+hr],1); xs,vs=PR._pied(ab); Q=PR.surface(xs,vs); res={}
    ax=PR._axes(); Qr=Q
    sx=np.interp
    for nom,E in (eyes or CAM).items():
        d=E-Q; L=np.linalg.norm(d,axis=1,keepdims=True); d=d/L*mm; vis=np.ones(len(Q),bool)
        for st in np.r_[np.arange(.6,20,.5),np.arange(20,130,1.0)]:
            p=Q+d*st; xx=xs.copy()
            for _ in range(2):
                T2=PR._lit(np.clip(xx,281,559)); q0,qW,qM=PR._repere(T2); tt=np.cross(qM,qW); tt*=np.sign((tt*t_).sum(1))[:,None]; xx=xx+((p-q0)*tt).sum(1)*IN
            q0,qW,qM=PR._repere(PR._lit(np.clip(xx,281,559))); ww=((p-q0)*qW).sum(1)*IN; zz=-((p-q0)*qM).sum(1)*IN
            surf=map_coordinates(Wg,[(xx-X[0])/2,zz/.5],order=1,mode="nearest"); vis&=~((zz>0)&(ww<surf-.05))
        dz=ax["nf"]; ar=np.abs((d/mm)@dz)*(PR.LONG*PR.LARG*.92/len(Q)); res[nom]=(int(100*vis.mean()),round(float((ar*vis).sum()),0))
    out["vu % (mm2)"]=res
    eb=PR._axes()["R"][:,1]; T0=PR._lit(np.array([PR.XC])); _,W0,M0=(k[0] for k in PR._repere(T0)); nf=PR._axes()["nf"]; out["ouverture deg"]=round(float(np.degrees(np.arccos(nf@M0))),1)
    e=PR._forme(np.arange(200,600,.5)); out["long 5/50/80"]=[float((e>k).sum()/2) for k in (.05,.5,.8)]
    rim=PR._pied(PR._stade(PR.R0,46)); R3=PR.surface(*rim); xr=PR._repere(PR._lit(rim[0])); wr=((R3-xr[0])*xr[1]).sum(1)*IN; zr=-((R3-xr[0])*xr[2]).sum(1)*IN; out["bord creux z,w (max z)"]=(round(float(zr.max()),1),round(float(wr[zr.argmax()]),1)); out["bord creux z min"]=round(float(zr.min()),1)
    for k in ("d","f","g","ouverte","pilote55"):          # largeur vue du bossage au-dela du bord droit / largeur du montant 68,6
        x0=PR.XC; P,t,W,M=repere(x0); dd=P-CAM[k]; kk=(dd@W)/-(dd@M); out["part vue "+k]="%.1f mm, %.0f %%"%(((Cc[:,0]-kk*Cc[:,1]).max()),100*(Cc[:,0]-kk*Cc[:,1]).max()/68.6)
    if verb:
        for a,b_ in out.items(): print("  ",a,b_)
        i=np.linspace(0,len(Cc)-1,16).astype(int); print("   coupe",[(round(float(a),1),round(float(b),1)) for a,b in Cc[i]]); i=np.linspace(0,len(H)-1,12).astype(int); print("   nu",[(round(float(a),1),round(float(b),1)) for a,b in H[i]])
    return out
