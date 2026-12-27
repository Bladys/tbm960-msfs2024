# essai_sol.py avant|apres : passe la source de l'avion (refonte/avion/projet) dans cabine.tout, ecrit dans parois/v/sol_<nom> ; ne touche pas a l'integration
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; n=sys.argv[1]; sys.path.insert(0,T+("cockpit_d/integration/outils" if n=="apres" else "refonte/porte6/avant_montage/retours6_parois")); sys.path.insert(1,T+"cockpit_d/integration/outils")
import cabine as C
if n!="apres": C.MOI=T+"cockpit_d/integration"
for q in (0,1): r=C.tout(q,C.SRC+"model",T+"refonte/retours_copie6/parois/v/sol_"+n,False); print(q,r["avant"],r["apres"],{k:v for k,v in r["noeuds"].items() if "MOQUETTE" in k})
