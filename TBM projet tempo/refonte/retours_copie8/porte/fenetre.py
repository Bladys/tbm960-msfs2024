# contours de notre fenetre projetes sur les photos calees du vrai : rouge = bord de la glace (exterieur), jaune = arete de l'ebrasement cote cabine, bleu = tour de porte
import sys, io, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
with contextlib.redirect_stdout(io.StringIO()): import cale02 as A
import peau as K, pieces6_prise as PR; from PIL import Image, ImageDraw
D="refonte/retours_copie8/porte/"
def pts(c,n=1500): L=c.longueur_mm if not callable(c.longueur_mm) else c.longueur_mm(); return K.point(c.a(np.linspace(0,L,n)[:-1]))
CO={"glace":(pts(K.C("vitre_porte")),(255,60,60)),"arete":(pts(PR.contour()),(255,220,0)),"porte":(pts(K.C("porte_pilote")),(80,160,255))}
if __name__=="__main__":
    for nom,f,cal,w0 in (("p14","refonte/retours_copie8/photos/p14.jpg","cale3_0",1171),("n964","refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg","cale964_0",1440),("fh","refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg","calefh_0",1449)):
        I=Image.open(f).convert("RGB"); w=np.load(D+cal+".npy"); k=I.width/w0; R=I.copy(); R=R.resize((w0*2,int(R.height*w0*2/R.width)),Image.LANCZOS); d=ImageDraw.Draw(R)
        for P,c in CO.values(): q=A.pr(w,P)*2; [d.ellipse((x-1.6,y-1.6,x+1.6,y+1.6),fill=c) for x,y in q if -9<x<R.width+9 and -9<y<R.height+9]
        q=np.concatenate([A.pr(w,CO["glace"][0]),A.pr(w,CO["arete"][0])])*2; a,b=q.min(0)-90,q.max(0)+90; R=R.crop((max(int(a[0]),0),max(int(a[1]),0),min(int(b[0]),R.width),min(int(b[1]),R.height))); R.save(D+"fen_%s.jpg"%nom,quality=92); print(nom,R.size,"oeil",w[3:6].round(1),"f",w[6:].round(0))
