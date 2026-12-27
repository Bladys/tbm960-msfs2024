# normale de l'anneau et repere local (X normale vers l'exterieur, Y axe de la douille vers le haut, Z vers l'avant) dans le repere du faisceau, d'apres les ellipses du roulement
import sys, json, math
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.path.insert(0,W+"/train/travail/verin/outils")
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
J=json.load(open(W+"/train/travail/verin/faisceau_att3.json")); F_,K1=J["f"],J["k1"]; PT={k:np.array(p) for k,p in J["points"].items()}
def cam(v): p=np.array(J["poses"][v]); return Rot.from_rotvec(p[:3]).as_matrix(),p[3:6]
def pj(v,P,retourne=True):
    R,t=cam(v); q=np.atleast_2d(np.asarray(P,float))@R.T+t; a,b=q[:,0]/q[:,2],q[:,1]/q[:,2]; g=1+K1*(a*a+b*b); u,w=F_*a*g+475,F_*b*g+356
    if v.startswith("lh") and retourne: u=950-u
    return np.stack([u,w],1)
def centre(v): R,t=cam(v); return -R.T@t
# extremes (gauche, droite, haut, bas) du bord exterieur du roulement ; cote i : face interieure (affleurante), e : face exterieure (cuvette)
EL={"rh1":("i",658.5,703,482,523),"rh2":("e",622.5,659,306.5,None),"rh4":("i",809.5,851,399.5,440),"lh3":("i",610.5,648.5,170.5,209),"rh3":("e",566,603.5,186.5,221),"lh1":("e",678.5,717,418,454)}
th=np.linspace(0,2*np.pi,181)[:-1]
def rond(c,n,r):
    a=np.cross(n,(0,0,1.)); a/=np.linalg.norm(a); b=np.cross(n,a); return c+r*(np.cos(th)[:,None]*a+np.sin(th)[:,None]*b)
def res(x,brut=False):
    n=np.array([math.cos(x[0])*math.cos(x[1]),math.sin(x[1]),math.sin(x[0])*math.cos(x[1])]); ci=x[2:5]; ce=ci+n*x[5]; r=[]
    for v,(s,g,d,h,b) in EL.items():
        u=pj(v,rond(ci if s=="i" else ce,n,x[6] if s=="i" else x[7])); 
        for val,ob in ((u[:,0].min(),g),(u[:,0].max(),d),(u[:,1].min(),h),(u[:,1].max(),b)):
            if ob is not None: r.append(val-ob)
    return np.array(r) if brut else np.r_[r,(x[6]-.92)*20,(x[7]-.92)*20,(x[5]-.6)*5]
best=None
for a0 in np.radians([-50,-30,0,30]):
    for b0 in np.radians([-40,-15,15,40]):
        s=least_squares(res,np.r_[a0,b0,PT["RC"]-np.array([.3,0,0]),.6,.92,.92])
        if best is None or s.cost<best.cost: best=s
x=best.x; n=np.array([math.cos(x[0])*math.cos(x[1]),math.sin(x[1]),math.sin(x[0])*math.cos(x[1])]); ci,ce=x[2:5],x[2:5]+n*x[5]
if n[0]<0: print("normale retournee")
r=res(x,True); print("eqm %.2f px, normale %s, centres %s %s, epaisseur %.2f, rayons %.2f %.2f"%(math.sqrt((r**2).mean()),np.round(n,3),np.round(ci,2),np.round(ce,2),x[5],x[6],x[7]))
ax=PT["Sa"]-PT["Sb"]; ax/=np.linalg.norm(ax); print("angle normale / axe de la douille %.1f deg"%math.degrees(math.acos(n@ax)))
X=n; Y=ax-(ax@X)*X; Y/=np.linalg.norm(Y); Z=np.cross(X,Y); L=np.stack([X,Y,Z]); C0=(ci+ce)/2
loc=lambda p: L@(np.asarray(p,float)-C0)
glob=lambda q: C0+np.asarray(q,float)@L
if __name__=="__main__":
    import cotes_train as K
    KL=np.array(K.H2T)[:3,:3]; c1=np.array([6.9,*np.array(K.PIVOT)[1:]])
    print("points dans le repere de l'anneau (x exterieur, y le long de la douille, z avant) ; a cote, la meme chose dans K")
    for k,p in PT.items(): print("  %-4s"%k,np.round(loc(p),2))
    for k,p in (("A",K.PATTE_A["chape"]),("B",K.PATTE_B["bout"]),("C",K.PATTE_C["bout"]),("arbre",(4.5,K.ARBRE[1],K.ARBRE[2])),("coude",(6.7,*K.PATTE_RECENTRAGE["coude"])),("pointe",(6.7,*K.PATTE_RECENTRAGE["pointe"]))): print("  K %-6s"%k,np.round(KL@(np.array(p,float)-c1),2))
    json.dump(dict(L=L.tolist(),C0=C0.tolist()),open(W+"/train/travail/verin/repere_anneau.json","w"))
    for v in J["poses"]: print(v,"camera (repere anneau)",np.round(loc(centre(v)),1))
