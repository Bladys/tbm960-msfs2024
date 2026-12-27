# -*- coding: utf-8 -*-
"""bilan.py : remplit le tableau des controles du LISEZMOI a partir des fichiers ecrits par les outils (controle.json, livraison_sieges.json, chaine.log, voisins.json, normales). `python bilan.py` affiche ; `python bilan.py ecrit` termine sortie/LISEZMOI.md."""
import json, os, re, sys
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/"; SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
lit = lambda p: json.load(open(p, encoding="utf8")) if os.path.exists(p) else None
mille = lambda n: "{:,}".format(int(n)).replace(",", " ")


def lignes():
    C = lit(Z + "sortie/controle.json"); L = lit(SOC + "assemblage/livraison_sieges.json"); V = lit(Z + "travail/voisins.json"); G = open(Z + "travail/chaine.log", encoding="utf8", errors="replace").read(); T = []; a = lambda q, r: T.append("| %s | %s |" % (q, r)); som = lambda k: sum(v if isinstance(v, (int, float)) else len(v) for v in C[k].values())
    a("Triangles", "%s sur %s permis" % (mille(C["triangles"]), mille(C["budget"]))); a("Nœuds", str(C["noeuds"]))
    a("Faces à plus de quatre côtés", som("ngones")); a("Arêtes partagées par trois faces", som("aretes_multiples")); a("Faces tournées en sens contraire", som("sens_contraire")); a("Faces en double, faces nulles", "%d et %d" % (som("doublons"), som("faces_nulles"))); a("Faces confondues", som("confondues"))
    m = re.findall(r"echelle ([\d.]+) px/mm : tient", G); a("Pixels du cuir", "%s par mm au plus dense" % (m[-1].replace(".", ",") if m else "?")); d = sorted(C["densite_px_mm"].values()); a("Densité par nœud", "de %.1f à %.1f px/mm, médiane %.1f" % (d[0], d[-1], d[len(d) // 2])); a("Pixels partagés", "%.0f %% (voulu, voir plus bas) ; aucun îlot hors du carré : %s" % (100 * C["textures"]["part"], "oui" if not C["textures"]["hors_carre"] else "NON"))
    a("Matières", ", ".join(C["matieres"])); a("Noms interdits", len(C["noms_interdits"])); k = C["collisions"]; a("Contacts entre mes pièces", "au repos %d, en mouvement %d, dans leur trou %d (tous normaux, voir plus bas)" % (len(k["au_repos"]), len(k["en_mouvement"]), len(k["dans_leur_trou"])))
    a("Livraison (outil du socle)", "?" if L is None else "%d défaut" % len(L)); a("Contacts avec les autres zones, toutes positions", "?" if V is None else (", ".join("%s (%d)" % (q, v["n"]) for q, v in V.items()) or "aucun")); return T, C


if __name__ == "__main__":
    T, C = lignes(); print("\n".join(T)); print("contacts :", json.dumps(C["collisions"], ensure_ascii=False)[:3000])
    if "ecrit" in sys.argv:
        b = Z + "sortie/LISEZMOI.md.brouillon"; s = open(b, encoding="utf8").read(); assert s.count("@@TABLEAU@@") == 1; open(Z + "sortie/LISEZMOI.md.neuf", "w", encoding="utf8", newline="\n").write(s.replace("@@TABLEAU@@", "\n".join(T))); os.replace(Z + "sortie/LISEZMOI.md.neuf", Z + "sortie/LISEZMOI.md"); print("LISEZMOI.md ecrit")
