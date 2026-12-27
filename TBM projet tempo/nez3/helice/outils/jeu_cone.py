import sys, importlib.util, numpy as np, math
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/"
def charge(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
for nom,p in (("base",W+"base/cotes.py"),("nouveau",W+"helice/src/cotes.py")):
    C=charge(p,nom); print(nom,"R_DECOUPE",C.R_DECOUPE,"L_DECOUPE",C.L_DECOUPE,"A_CONE_AR",C.A_CONE_AR,"A_CONE_AV",C.A_CONE_AV,"rayon a=0,-2,-3,ar",[round(float(C.rayon_cone(a)),2) for a in (0,-2,-3,C.A_CONE_AR)])
    # rayon balaye par chaque section
    for r in (8.5,9,9.4,9.6,9.8,9.92,10.05,10.2):
        P=np.vstack(C.section(r,64)); q=np.hypot(*P.T); print("   R %.2f  distance maxi a l'axe %.3f  (x %.2f .. %.2f, y %.2f .. %.2f)"%(r,q.max(),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()))
    # jeu avec la decoupe sur toute la course
    pire=(9,)
    for b in np.arange(-9.3,86.2,1.0):
        cb,sb=math.cos(math.radians(b)),math.sin(math.radians(b))
        for r in np.arange(8.6,10.6,.04):
            P=np.vstack(C.section(r,48)); t=cb*P[:,0]-sb*P[:,1]; a=sb*P[:,0]+cb*P[:,1]; rho=np.hypot(r,t)
            rc=np.array(C.rayon_cone(a)); k=(rho<rc+.02)&(rho>rc-C.E_CONE-.02)&(a>C.A_CONE_AR)
            if not k.any(): continue
            tt=np.abs(rho[k]*np.arcsin(np.clip(t[k]/rho[k],-1,1))); aa=a[k]
            j=np.where(aa>=0,C.R_DECOUPE-np.hypot(tt,aa),C.R_DECOUPE+np.clip(-aa/ -C.A_CONE_AR*1.6,0,1)*(C.L_DECOUPE-C.R_DECOUPE)-tt); i=int(j.argmin())
            if j[i]<pire[0]: pire=(float(j[i]),b,r,float(tt[i]),float(aa[i]))
    print("   jeu mini avec la decoupe : %.3f in a calage %.1f, R %.2f, t %.2f, a %.2f"%pire)
    # jante de la cloison : r = rc-E-.012, a de A_AR+.01 a A_AR+1.73 ; la pale ne doit pas y passer
    for deb in ((-2.12,-2.62) if nom=="nouveau" else (-2.12,)):
        pire=(9,)
        for b in np.arange(-9.3,86.2,1.0):
            cb,sb=math.cos(math.radians(b)),math.sin(math.radians(b))
            for r in np.arange(7.5,10.2,.05):
                P=np.vstack(C.section(r,48)); a=sb*P[:,0]+cb*P[:,1]; t=cb*P[:,0]-sb*P[:,1]; rho=np.hypot(r,t); k=(rho>8.9)&(rho<np.array(C.rayon_cone(a)))
                if k.any() and (a[k].min()-deb)<pire[0]: pire=(float(a[k].min()-deb),b,r)
        print("   jante a partir de %.2f : jeu axial mini %.3f a calage %.1f R %.2f"%(deb,*pire))
