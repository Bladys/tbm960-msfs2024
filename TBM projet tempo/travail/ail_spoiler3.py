# Ajuste echelle k (1 = photo piece a 2.9 px/mm) et braquage d du spoiler gauche de N2PD
# Observations (mm, projetees perpendiculairement a la visee) mesurees depuis le bord arriere du logement
import numpy as np
obs=dict(T=61.1,B=43.3,L=34.0,F=18.7)   # sommet BF, arete basse de la face arriere, bord bas visible, bas de la levre avant
# profil du spoiler (mm a k=1), repere charniere, position fermee : (s vers l'arriere, n vers le haut)
ha,hb,ch,ep,dc,lc=34.4,14.5,91.5,2.5,17.5,46.0
def pts(k):
    LE=(ha,hb); LEb=(ha,hb-ep); TE=(ha+ch,hb); TEb=(ha+ch,hb-dc); BF=(ha+ch-lc,hb-dc); BFh=(ha+ch-lc-5,hb-ep)
    return np.array([LE,LEb,TE,TEb,BF,BFh])*k
best=[]
for k in np.arange(.70,1.21,.01):
    P=pts(k)
    for d in np.arange(10,50,.5):
        c,s=np.cos(np.radians(d)),np.sin(np.radians(d))
        Q=np.c_[P[:,0]*c-P[:,1]*s, P[:,0]*s+P[:,1]*c]
        for e in (13,14,15,16,17):
            ce,se=np.cos(np.radians(e)),np.sin(np.radians(e))
            v=Q[:,1]*ce-Q[:,0]*se
            for jeu in (4,):
                R=np.array([(ha+ch)*k+jeu, hb*k]); vR=R[1]*ce-R[0]*se
                T,B,L=v[2]-vR, v[3]-vR, min(v[0],v[1],v[4],v[5],v[3])-vR
                F=np.array([ha*k-3,hb*k-2])@np.array([-se,ce])-vR
                err=((T-obs['T'])/2.5)**2+((B-obs['B'])/2.5)**2+((L-obs['L'])/2.5)**2+((F-obs['F'])/4)**2
                best.append((err,k,d,e,T,B,L,F))
best.sort(); 
print("err   k    delta  e    T     B     L     F   corde")
for b in best[:14]: print("%.2f %.2f %.1f %d  %.1f %.1f %.1f %.1f  %.0f"%(*b,ch*b[1]))
print("meilleur pour chaque k")
for k in np.arange(.70,1.21,.05):
    b=min((x for x in best if abs(x[1]-k)<.006),key=lambda x:x[0]); print("%.2f %.2f %.1f %d  %.1f %.1f %.1f %.1f  corde %.0f"%(*b,ch*b[1]))
