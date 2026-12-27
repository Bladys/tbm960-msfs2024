# N330KT : la camera est calee sur la rampe elle-meme (tube, vis S, racine) et, pour K, K2, P, b, c, d, sur la droite de visee de N2PD (profondeur inconnue) ; les bords de baie ne servent plus que d'appoint
import sys; sys.path.insert(0,".")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from kt_cam5 import *
BORD=BORD[::4]; BAR=BAR[::5]; CO["I disque"]=((1043,1458),None)
RA=(cr(975,558),)      # centre du bord du tube
def sur(p,z):      # point de N2PD a la profondeur z du plan lace
    s,y=coupe_plan(p,24.2,-197.06,3.64,z); return H(s,y,z)
def sura(p,a): o,d=rayon(p); l=(a-o[2])/d[2]; return o+l*d
def bundle(sb,sa,f0=2200,sf=900,sc=60,xmin=30.,sp=2.,prP=None,verb=True):
    def r_(q):
        c=q[:10]; zP,zK,zK2,ab,ad=q[10:15]
        r=[ecarts(c,BORD,UB)/sb,ecarts(c,BAR,UA)/sa,Z.tubebas(c)/2.,((c[7]-950)/sc,(c[8]-607)/sc,(c[6]-f0)/sf,c[9]/.03,min(c[0]-xmin,0)/.5,(zK-zK2)/.05,(ab-ad)/.15)]
        r.append((pd(c,H(*s_,.49))[0]-cr(455,981))/sp); r.append((pd(c,H(*A0,0))[0]-cr(975,558))/4.)
        for X,u in ((sur(CO["P (face de bague)"][0],zP),CO["P (face de bague)"][1]),(sur(CO["K tete"][0],zK),CO["K tete"][1]),(sur(CO["K2 tete"][0],zK2),CO["K2 tete"][1]),(sura(CO["b"][0],ab),CO["b"][1]),(sura(CO["c"][0],ab),CO["c"][1]),(sura(CO["d"][0],ad),CO["d"][1])): r.append((pd(c,X)[0]-cr(*u))/sp)
        if prP is not None: r.append(((zP-prP)/.02,))
        return np.concatenate([np.ravel(x) for x in r])
    best=None
    for cx,ca,cy,az in ((50,-265,12,60),(36,-250,14,70)):
        q0=np.r_[cx,cy,ca,np.radians(az),-.12,0,f0,950,607,0,.3,.1,.1,-195.9,-195.9]
        try: r=least_squares(r_,q0,loss="soft_l1",max_nfev=120,x_scale=np.r_[10,10,10,.1,.1,.1,300,30,30,.05,.3,.3,.3,.3,.3])
        except Exception as x: continue
        if best is None or r.cost<best.cost: best=r
    q=best.x; c=q[:10]
    if verb:
        print("cout %.2f"%best.cost,"camera",np.round(c[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f k1 %.3f"%(*np.degrees(c[3:6]),*c[6:])); print("   zP %.2f zK %.2f zK2 %.2f a_b %.2f a_d %.2f"%tuple(q[10:]),"| P",np.round(coupe_plan(CO["P (face de bague)"][0],24.2,-197.06,3.64,q[10]),2),"K",np.round(coupe_plan(CO["K tete"][0],24.2,-197.06,3.64,q[11]),2),"K2",np.round(coupe_plan(CO["K2 tete"][0],24.2,-197.06,3.64,q[12]),2),"b",np.round(sura(CO["b"][0],q[13]),2),"c",np.round(sura(CO["c"][0],q[13]),2),"d",np.round(sura(CO["d"][0],q[14]),2))
        print("   S",np.round(pd(c,H(*s_,.49))[0]-cr(455,981),1),"racine",np.round(pd(c,H(*A0,0))[0]-cr(975,558),1),*[(n,np.round(pd(c,X)[0]-cr(*CO[k_][1]),1).tolist()) for n,k_,X in (("P","P (face de bague)",sur(CO["P (face de bague)"][0],q[10])),("K","K tete",sur(CO["K tete"][0],q[11])),("K2","K2 tete",sur(CO["K2 tete"][0],q[12])),("b","b",sura(CO["b"][0],q[13])),("c","c",sura(CO["c"][0],q[13])),("d","d",sura(CO["d"][0],q[14])))],"tube bas",np.round(Z.tubebas(c),1).tolist())
        print("   bord av",np.round(ecarts(c,BORD,UB),0).astype(int).tolist(),"bord ar",np.round(ecarts(c,BAR,UA),0).astype(int).tolist(),"hublots",np.round(pd(c,PTS["R1"][0])[0]-PTS["R1"][1],0).tolist(),np.round(pd(c,PTS["R2"][0])[0]-PTS["R2"][1],0).tolist())
    return q,best.cost
if __name__=="__main__":
    for sb,sa in ((15,15),(40,15),(40,40)): print("== sigma bords",sb,sa,flush=True); q,_=bundle(sb,sa); np.save("cam_kt7_%d_%d.npy"%(sb,sa),q); sys.stdout.flush()
    print("== cout en fonction de zP impose (bords 15,15)")
    for zP in (.0,.2,.4,.7,1.0): q,c=bundle(15,15,prP=zP,verb=False); print("   zP %.2f cout %.2f camera %s f %.0f zK %.2f a_b %.2f"%(zP,c,np.round(q[:3],0),q[6],q[11],q[13]),flush=True)
