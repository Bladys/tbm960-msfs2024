# essaie.py <nom> <dossier poste> <dossier fuselage> [lissage...] : facteurs neufs sur les cartes de lumiere existantes, mesure aux joints (rien n'est ecrit sauf cartes du dossier reprise/)
import sys, os, time; sys.path[:0]=["refonte/retours_copie6/lumiere/reprise","cockpit_d/socle","refonte/porte6/src"]; import joint_fin as J, ensemble as EN, ensemble_fus as EF, numpy as np
L=J.L; T=J.T; EN.SORT=sys.argv[2]; fus=T+"refonte/porte6/montage/fus"; im=lambda f:np.asarray(J.Image.open(f).convert("RGB"))[...,0]/255.
pro=im(L+"reprise/contact_coque_1751.png") if os.path.exists(L+"reprise/contact_coque_1751.png") else im(T+"cockpit_d/zones/coque/sortie/texture/CKP_COQUE_COMP.png"); G=J.geo(); K="TBM960_CABINE_PAROIS_COMP.png"; brut=im(L+"essai/%s/%s"%(sys.argv[1],K))
for s in [a for a in sys.argv[4:] if a!="detail"]:
    t=time.time(); EN.LISSAGE=float(s); c=EN.facteur("coque",4096); t1=time.time(); p=EF.facteur("C","parois",fus,sys.argv[3],brut.shape[0]); print("%.0f s, %.0f s"%(t1-t,time.time()-t1)); e={"_":"final6","CKP_COQUE_COMP.png":pro*c,K:brut*p}; J.dit("lissage "+s,G,J.lit(G,e),"detail" in sys.argv)
