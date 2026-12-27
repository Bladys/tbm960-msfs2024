# a la distance ou chaque niveau remplace le precedent (ecran 1440 lignes, champ vertical 50 degres) : niveau q-1 a gauche, niveau q a droite, ecart d'image dessous en chiffre
import sys
from faces import *
from PIL import Image
IN=.0254;H=1440;FOV=50
nom=sys.argv[1];ouv=int(sys.argv[2]);S=dict(FUSELAGE=(155.3,46,16,5),CAPOT=(45,18,7,2),MOTEUR=(100,70,36,13,3.5),TRAIN=(60,28,8,2.5),HELICE=(60,25,8,2))[nom]
pose=dict(O1) if ouv else dict(F0)
def pr(l,q=nom):
    g=G(q,l)
    def ok(n):
        if n.startswith(('PROP_ROTATION','CONE_OMBRE','ROUE_FLOUE')): return False
        i=g.idx[n];L=[n]
        while i in g.par: i=g.par[i];L.append(g.N[i]['name'])
        if q=='MOTEUR': return ('MOTEUR_PUITS' not in L) if ouv else ('COMPARTIMENT_MOTEUR' not in L)
        if not ouv and 'GPU_CABLE' in L: return False
        return True
    return [dict(p,modele=q) for p in g.prims(pose,ok)]
P0=np.concatenate([p['P'] for p in pr(0)]);c0=(P0.min(0)+P0.max(0))/2;R=np.linalg.norm(P0-c0,axis=1).max();print(nom,'rayon %.2f m centre'%R,np.round(c0/IN,1))
V=dict(avg=(55,10),g=(90,12),avd=(-55,10),d=(-90,12),ar=(150,12),bas=(60,-28))
sel=sys.argv[3].split(',') if len(sys.argv)>3 else list(V)
niv=[int(x) for x in sys.argv[4]] if len(sys.argv)>4 else range(1,len(S)+1)
L=[]
for q in niv:
    D=2*R/(S[q-1]/100*2*np.tan(np.radians(FOV/2)));foc=H/2/np.tan(np.radians(FOV/2));cote=int(min(1100,2*R/D*foc*1.02));A=pr(q-1);B=pr(q)
    print('  niveau %d a partir de %.1f m, %d pixels'%(q,D,cote),flush=True);li=[]
    # autour : les autres modeles, au niveau 1, pour cacher ce qui doit l'etre
    autres=[]
    for o in ('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
        if o!=nom: autres+=pr(min(1 if q<3 else 2,4),o)
    for v in sel:
        az,el=V[v];a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);k=2 if cote<500 else 1
        C=cam(c0+d*D,c0,2*np.degrees(np.arctan(cote/2/foc)),cote*k,cote*k);im=[]
        for X in (A,B):
            i=rendre(X+autres,C,tt=1024,near=.05,amb=.6)[0];i=np.asarray(Image.fromarray((np.clip(i,0,1)*255).astype(np.uint8)).resize((cote,cote),Image.BOX)).astype(float);im.append(i)
        dif=np.abs(im[0]-im[1]).max(2);dd=nd.uniform_filter(dif,5);y,x=np.unravel_index(np.argmax(dd),dd.shape)
        print('     %-4s pixels changes de plus de 60 : %5d (%.2f %%)  pire zone px(%d,%d) ecart moyen %.0f'%(v,(dif>60).sum(),100*(dif>60).mean(),x,y,dd.max()),flush=True)
        t=560;li.append(np.concatenate([np.asarray(Image.fromarray(i.astype(np.uint8)).resize((t,t),Image.LANCZOS if cote>t else Image.NEAREST)) for i in im],1))
    L.append(np.concatenate(li,1))
Image.fromarray(np.concatenate(L,0)).save('passage_%s_%d.png'%(nom,ouv))
