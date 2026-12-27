import os
G="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/cuit.py"; t=open(G,encoding="utf-8").read(); q='if "sans_cuisson" not in a: cuire.zone(ZONE, taille, sortie=tex); print('; assert t.count(q)==1
t=t.replace(q,'''vitres = [o for o in coll("BAS").objects if o.name.endswith("_VERRE")]      # une vitre ne doit pas faire d'ombre sur ce qu'elle couvre
if "sans_cuisson" not in a:
    for o in vitres: coll("BAS").objects.unlink(o)
    cuire.zone(ZONE, taille, sortie=tex)
    for o in vitres: coll("BAS").objects.link(o)
    print('''); open(G+".neuf","w",encoding="utf-8").write(t); os.replace(G+".neuf",G); print(t[900:1900])
