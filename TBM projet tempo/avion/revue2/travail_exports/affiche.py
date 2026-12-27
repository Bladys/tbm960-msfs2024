from gl import *
T={}
for m,n in LODS.items():
    for l in range(n):
        for p in G(m,l).prims({}): T[(m,l,p['noeud'])]=T.get((m,l,p['noeud']),0)+len(p['I'])
def som(l0,f): return sum(v for (m,l,n),v in T.items() if l==l0 and f(m,n))
cache=lambda n:n.startswith(('PROP_ROTATION','CONE_OMBRE','ROUE_FLOUE','ROUE_COLL','GPU_CABLE'))
tot=som(0,lambda m,n:True);pu=som(0,lambda m,n:n.startswith('MOTEUR_PUITS'));comp=som(0,lambda m,n:m=='MOTEUR' and n.startswith(('ENTOURAGE','MOTEUR_AV','MOTEUR_GEN','MOTEUR_ARR','MOTEUR_FAI','TAMIS','BOUCHON')))
c=som(0,lambda m,n:cache(n));print('total',tot,'MOTEUR_PUITS',pu,'compartiment',comp,'caches au repos',c)
print('capot ouvert affiche',tot-pu,'dont hors caches',tot-pu-c,'; capot ferme train sorti',tot-comp,'hors caches',tot-comp-c)
print({n:v for (m,l,n),v in T.items() if m=='MOTEUR' and l==0})
print('PUITS par niveau',[som(l,lambda m,n:n.startswith('MOTEUR_PUITS')) for l in range(3)])
S=dict(HELICE=3.16,CAPOT=2.49,MOTEUR=2.46,TRAIN=2.05,FUSELAGE=11.16);E=dict(HELICE=(60,25,8,2,0),CAPOT=(45.7,18,7,2,0),MOTEUR=(156.4,70,36,13,3.5,0),TRAIN=(90.7,28,8,2.5,0),FUSELAGE=(152.5,58.7,14.4,5.4,0))
for t,lim in ((100,1500000),(75,700000),(55,350000),(35,100000),(8,50000),(5,10000),(1,100)):
    s=0;q=[]
    for m in S:
        z=t*S[m]/S['FUSELAGE'];l=next(i for i,e in enumerate(E[m]) if z>=e);q.append((m,l));s+=sum(v for (a,b,n),v in T.items() if a==m and b==l)
    print('taille',t,'% : affiches',s,'limite',lim,q)
