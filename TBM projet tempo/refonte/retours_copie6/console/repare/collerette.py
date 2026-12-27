# essai de la collerette : pieces 0 du code actuel et de la sauvegarde, vues rapides, croisements sur toute la course
import sys,os,json,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/console/outils"]; R=T+"refonte/retours_copie6/console/repare/"
import fixes as FX, mobiles as MO, vite, heurts as HE; from cotes import *; from forme import *
def tri(p): return np.array([(f[0],f[i],f[i+1]) for f in p.f for i in range(1,len(f)-1)],int)
P={k:(app(M,p.v)*MM,tri(p),None) for k,(p,M) in FX.dos(0).items()}; L=m_levier(TH_IDLE); t=MO.tige(0); s=MO.sillon(0)
P["CON_001"]=(app(L,t.v)*MM,tri(t),None); P["CON_001_TOILE"]=(app(L,s.v)*MM,tri(s),None); print("triangles tige",len(P["CON_001"][1]))
m=dict(genre="rotation",axe=[1,0,0],pivot=PIV); n=0
if "croise" in sys.argv:
    for d in np.arange(-23.4,31,1.): 
        Q=HE.bouge(P["CON_001"][0],HE.mvt(m,d)); S=HE.bouge(P["CON_001_TOILE"][0],HE.mvt(m,max(d,-8.2))); a=len(HE.croise(Q,P["CON_001"][1],*P["CONSOLE_DOS"][:2])); b=len(HE.croise(Q,P["CON_001"][1],S,P["CON_001_TOILE"][1])); n+=a+b
        if a or b: X=np.linalg.inv(m_levier(TH_IDLE-d)); Y=HE.croise(Q,P["CON_001"][1],*P["CONSOLE_DOS"][:2]) if a else HE.croise(Q,P["CON_001"][1],S,P["CON_001_TOILE"][1]); print("%.1f dos %d toile %d"%(d,a,b),app(X,Y/MM).min(0).round(1),app(X,Y/MM).max(0).round(1))
    print("croisements au total",n)
for nom,d in (("max",28.),("mi",15.),("idle",0.),("rev",-23.4)):
    if nom not in sys.argv: continue
    E={"DOS":P["CONSOLE_DOS"],"TIGE":(HE.bouge(P["CON_001"][0],HE.mvt(m,d)),P["CON_001"][1],None),"TOILE":(HE.bouge(P["CON_001_TOILE"][0],HE.mvt(m,max(d,-8.2))),P["CON_001_TOILE"][1],None)}
    c=app(m_levier(TH_IDLE-d),np.array([[0,117.,4.]]))[0]; vite.vue(E,c+np.array([2.0,4.2,-4.6]),c,24,1200,800,aretes="arete" in sys.argv).save(R+"col_%s.png"%nom)
