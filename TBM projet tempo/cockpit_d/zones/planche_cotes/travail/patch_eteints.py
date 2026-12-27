import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
t=open(S+"construit.py",encoding="utf-8").read()
t=une(t,'MA.ajoute("face_grise", (112, 114, 117), .32','MA.ajoute("face_grise", (96, 98, 101), .32'); t=une(t,'MA.ajoute("face_claire", (140, 142, 146), .28','MA.ajoute("face_claire", (122, 124, 128), .28')
t=une(t,'MA.ajoute("voyant_train", (92, 84, 77), .40, libelle="voyant du train eteint, beige gris")','MA.ajoute("voyant_train", (78, 74, 69), .40, libelle="voyant du train eteint, gris beige un peu plus clair que la tole (photos 03e et 03g)")')
open(S+"construit.py.neuf","w",encoding="utf-8").write(t); os.replace(S+"construit.py.neuf",S+"construit.py")
f=open(S+"familles.py",encoding="utf-8").read()
f=une(f,'L = tour([(l / 2 - .1, s + .16)], n, "CKP_VOYANTS")','L = tour([(l / 2 - .5, s + .16)], n, "CKP_VOYANTS")      # un lisere sombre reste autour du disque allume (photo 03e)')
open(S+"familles.py.neuf","w",encoding="utf-8").write(f); os.replace(S+"familles.py.neuf",S+"familles.py"); print("ok")
