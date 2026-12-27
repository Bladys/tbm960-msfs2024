# perime.py : un raccord qui ne va plus avec sa carte de lumiere est-il annonce, et ignore ? (dossier d'essai, copies)
import sys,os,shutil,numpy as np; sys.path[:0]=["cockpit_d/socle","refonte/porte6/src","refonte/avion/src/fuselage"]; import ensemble as EN, ensemble_fus as EF, jeux_fus as JF
R="refonte/retours_copie6/lumiere/reprise/"; d=R+"perime/"; os.makedirs(d,exist_ok=True)
for f in("coque.npy","coque.json","coque_raccord.npz"): shutil.copy2(R+"poste/"+f,d+f)
for f in("fus_C.npz","fus_C.json","raccord_C.npz"): shutil.copy2(R+"ens/"+f,d+f)
EN.SORT=d; F="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/fus"
def tour(n): print("--",n); a=EN.facteur("coque",2048); b=EN.facteur("coque",2048,raccord=False); c=EF.facteur("C",JF.JEUX["C"]["nom"],F,d,2048); e=EF.facteur("C",JF.JEUX["C"]["nom"],F,d,2048,raccord=False); print("   raccord applique : coque",not np.allclose(a,b)," C",not np.allclose(c,e))
tour("en ordre")
a=np.load(d+"coque.npy"); a[0,0]+=.001; np.save(d+"coque.npy",a); z=dict(np.load(d+"fus_C.npz")); np.savez(d+"fus_C.npz",**z)
tour("cartes de lumiere changees apres le raccord")
