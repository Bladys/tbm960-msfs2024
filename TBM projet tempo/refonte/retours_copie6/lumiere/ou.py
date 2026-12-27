# ou.py <essai>... : ou restent les marches au-dela de 10 % entre CKP_COQUE et TBM960_*, par couple de pieces
import json,sys,collections,numpy as np
for e in sys.argv[1:]:
    D=json.load(open("refonte/retours_copie6/lumiere/ombres/%s_marches.json"%e,encoding="utf-8")); G=collections.defaultdict(list)
    for q in D["marches"]:
        if q["meme_couleur"] and any(c.startswith("CKP_COQUE") for c in q["cartes"]) and any(c.startswith("TBM960") for c in q["cartes"]): G[(q["pieces"][0],q["cartes"][1][7:20])].append(q)
    print("==",e)
    for k,l in sorted(G.items(),key=lambda x:-sum(q["ecart_joint"]>.1 for q in x[1])):
        x=np.array([q["ecart_joint"] for q in l]); s=[q for q in l if q["ecart_joint"]>.1]; z=np.array([q["point"][2]/.0254 for q in l]); print("  %-22s %-14s %3d points, median %4.1f %%, %3d au-dela | poste plus sombre %d | a %s"%(k[0][:22],k[1],len(l),100*np.median(x),len(s),sum(q["au_joint"][0]<q["au_joint"][1] for q in s)," ".join("%s:%d"%(n,((x>.1)&(z>=lo)&(z<hi)).sum()) for n,lo,hi in((">-120",-120,0),("-135",-135,-120),("-150",-150,-135),("-165",-165,-150),("ar",-999,-165)))))
