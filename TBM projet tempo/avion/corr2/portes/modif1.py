# -*- coding: utf-8 -*-
# premiere serie de corrections : chaque ancien texte doit etre present exactement une fois
import io, sys
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/portes/src/fuselage/"
def rem(f, L):
    s = open(f, "rb").read().decode("utf-8"); crlf = "\r\n" in s
    for a, b in L:
        if crlf: a, b = a.replace("\n", "\r\n"), b.replace("\n", "\r\n")
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(f, "wb").write(s.encode("utf-8")); print("ok", f.split("/")[-1], len(L), "crlf" if crlf else "lf")
geo = [("""    if recalcul:
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if any(len(e.link_faces) > 1 for e in f.edges)])      # une face sans voisine (aplat, lettre) garde le sens que la piece lui a donne
""", """    if recalcul:
        libres = coques_ouvertes(bm) if getattr(piece, "sens", False) else set()
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f not in libres and any(len(e.link_faces) > 1 for e in f.edges)])      # une face sans voisine (aplat, lettre) garde le sens que la piece lui a donne
"""),
("""def en_maillage(piece, nom,""", """def garde_sens(piece):
    \"\"\"Les coques ouvertes de la piece (creux, coutures, toles sans epaisseur) garderont le sens donne a la creation : le calcul automatique n'est sur que pour les volumes fermes, et le simulateur ne dessine pas une face vue de dos.\"\"\"
    piece.sens = True
    return piece


def coques_ouvertes(bm):
    \"\"\"faces des groupes qui ont au moins une arete de bord\"\"\"
    vu, R = set(), set()
    for f0 in bm.faces:
        if f0 in vu:
            continue
        vu.add(f0); pile = [f0]; g = []; ouvert = False
        while pile:
            f = pile.pop(); g.append(f)
            for e in f.edges:
                ouvert |= len(e.link_faces) == 1
                for h in e.link_faces:
                    if h not in vu:
                        vu.add(h); pile.append(h)
        if ouvert:
            R.update(g)
    return R


def en_maillage(piece, nom,""")]
rem(D + "geo.py", geo); rem(D + "../geo.py", geo)
