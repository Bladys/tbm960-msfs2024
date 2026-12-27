import sys
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as MV2
M=np.array(MV2.etat(pilote=1.0)["PORTE_PILOTE"]); print(M.round(4).tolist())
for v in ("coinav;8,14,-122;23,13,-116.5;40","haut2;8,18,-128;18.5,26.5,-131.5;46","crete;14,24,-121;20.5,24,-130;44"):
    n,o,c,h=v.split(";"); f=lambda z:",".join("%.2f"%x for x in (M@np.r_[[float(q) for q in z.split(",")],1])[:3]); print(n+";"+f(o)+";"+f(c)+";"+h)
