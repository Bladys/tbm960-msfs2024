import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def ecrit(n,t): open(S+n+".neuf","w",encoding="utf-8").write(t); os.replace(S+n+".neuf",S+n)
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b)
f=open(S+"familles.py",encoding="utf-8").read()
f=une(f,"import plan as PL\n","import plan as PL, lettres\n")
f=une(f,'for c, (x, y, w, h) in dict(couleurs).items(): L[c] = P._disque_uv(quad(x - w / 2, x + w / 2, y - h / 2, y + h / 2, s - .34, "CKP_VOYANTS")); mv["LUM_" + c] = mv["MOBILE"]','for c, (x, y) in dict(couleurs).items(): L[c] = lettres.mot(c.split("_")[0], x, y, s - .33); mv["LUM_" + c] = mv["MOBILE"]')
f=une(f,'for c, (x, y, a, b) in dict(legendes).items(): L[c] = P._disque_uv(quad(x - a / 2, x + a / 2, y - b / 2, y + b / 2, 4.86, "CKP_VOYANTS")); mv["LUM_" + c] = mv["MOBILE"]','for c, (x, y) in dict(legendes).items(): L[c] = lettres.mot(c, x, y, 4.88); mv["LUM_" + c] = mv["MOBILE"]')
# visserie : contours plus ronds que ceux de la bibliotheque (10 et 14 cotes)
f+='''

# ------------------------------------------------------------------ visserie de la bibliotheque, avec une forme basse plus ronde (la planche se regarde de pres)
def vis_six(d, cle, fin):
    """Vis bombee a six pans creux : forme haute de l'atelier, forme basse a 16 cotes."""
    f = P.vis_bombee(d, cle=cle, fin=fin); h, s = 1.65, 1.15; R = d / 2; Rs = (R * R + h * h) / (2 * h); z = lambda r: math.sqrt(Rs * Rs - r * r) - (Rs - s); r0 = math.sqrt(Rs * Rs - (Rs - s) ** 2)
    return Famille(("vis_six", d, cle, fin), {"FIXE": tour([(r0, 0), (r0 * .84, z(r0 * .84)), (r0 * .52, z(r0 * .52))], 16, fin)}, f.haut)


def vis_plate(d, depasse=.12, fin="acier_zingue"):
    """Vis cruciforme fraisee : forme haute de l'atelier, forme basse a 24 cotes."""
    f = P.vis_fraisee(d, depasse, fin); return Famille(("vis_plate", d, depasse, fin), {"FIXE": tour([(d / 2, 0), (d / 2 - .28, depasse)], 24, fin)}, f.haut)
'''
ecrit("familles.py",f)
p=open(S+"places.py",encoding="utf-8").read()
p=une(p,"import pieces as P, familles as F\n","import pieces as P, familles as F, lettres\n")
p=une(p,'{"OFF": (0, -3.6, 11, 4.2), "ON": (0, 3.6, 11, 4.2)}','{"OFF": (0, -3.3), "ON": (0, 3.3)}')
p=une(p,'{"MICRO": (0, 3.6, 12, 4.2), "MASK": (0, -3.6, 12, 4.2)}','{"MICRO": (.6, 3.3), "MASK": (.6, -3.3)}')
p=une(p,'{"MAN": (0, 3.6, 11.5, 4.6), "AUTO": (0, -3.6, 11.5, 4.6)}','{"MAN": (0, 3.4), "AUTO": (0, -3.4)}')
p=une(p,'{"ON_VERT": (-3.4, 3.6, 5.8, 4.6), "ON_BLEU": (3.4, 3.6, 5.8, 4.6), "OFF": (0, -3.6, 11.5, 4.6)}','{"ON_VERT": (-3.4, 3.4), "ON_BLEU": (3.4, 3.4), "OFF": (0, -3.4)}')
p=une(p,'{"ON": (0, 3.6, 11.5, 4.6), "OFF": (0, -3.6, 11.5, 4.6)}','{"ON": (0, 3.4), "OFF": (0, -3.4)}')
p=une(p,'{"NORM": (0, 3.4, 11, 4.4), "DUMP": (0, -3.4, 11, 4.4)}','{"NORM": (.3, 3.2), "DUMP": (.3, -3.2)}')
p=une(p,'        L.append((code, fam, pl, u, v, k))','        q = {c: lettres.TEINTE[c] for c in fam.lum if c in lettres.TEINTE}      # les mots sont decoupes dans la maille : une cellule de couleur unie suffit\n        if q: k = dict(k, cellule={**q, **k.get("cellule", {})})\n        L.append((code, fam, pl, u, v, k))')
ecrit("places.py",p)
t=open(S+"textes.py",encoding="utf-8").read()
a=t.index('    for n, x in (("OFF", "BLANC"), ("ON", "VERT")'); b=t.index('    for c in ("BLANC", "BLEU", "VERT", "ROUGE", "AMBRE"): g.cellule('); t=t[:a]+t[b:]
t=une(t,'    for c in ("BLANC", "BLEU", "VERT", "ROUGE", "AMBRE"): g.cellule(c, 10.4, 10.4, c, rond=True)\n','')
ecrit("textes.py",t)
l=open(S+"livre.py",encoding="utf-8").read()
l=une(l,'couleur=COULEUR.get(x["cellule"], c)','couleur=COULEUR.get(c, COULEUR.get(x["cellule"], c))'); ecrit("livre.py",l)
c=open(S+"construit.py",encoding="utf-8").read()
c=une(c,'P.vis_bombee(6.2, cle=2.3, fin="vis_cuivree" if i in CUIVREES else "vis_brunie")','F.vis_six(6.2, 2.3, "vis_cuivree" if i in CUIVREES else "vis_brunie")')
c=une(c,'P.vis_fraisee(9.3)','F.vis_plate(9.3)')
c=une(c,'(r - .1, -prof), (.5, -prof)], 96, "planche")','(r - .1, -prof), (.5, -prof)], 96, fins=["planche"] * 4 + ["fond_joint"] * 3)      # le fond du lamage reste noir : un anneau sombre cerne chaque vis, comme sur 03b')
ecrit("construit.py",c); print("ok")
