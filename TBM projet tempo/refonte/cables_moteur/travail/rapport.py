"""rapport.py : tableaux du compte rendu (triangles avant et apres, fonction de chaque piece) -> tableaux.md"""
import re, json, sys, os
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/"
sys.argv = ["atelier.py"]; import atelier as AT
P = open(Z + "PASSATION.md", encoding="utf8").read(); a = P[P.index("### Source triangles BEFORE"):P.index("### Exported triangles BEFORE")]; b = P[P.index("### Exported triangles BEFORE"):P.index("### What touches")]
AL = dict(COMPRESSEUR="COMPRESSEUR_CLIM", ALTERNATEUR="ALTERNATEUR_SECOURS", RAMPES="RAMPES_CARBURANT", DEMARREUR="DEMARREUR_GENERATEUR", NEZ="NEZ_REDUCTEUR", RESERVOIR="RESERVOIR_HUILE", AGB="BOITIER_ACCESSOIRES", POMPE="POMPE_RECUPERATION", PLATINES="PLATINES_DROITES", VOYANT="VOYANT_HUILE", COUVERCLES="COUVERCLES_LATERAUX", BALAIS="BALAIS_DEGIVRAGE", FERRURES="FERRURES_CONDUIT", ARBRE="ARBRE_HELICE", JOINT_AV="JOINT_ENTREE_AV", TURBINE="TURBINE_PUISSANCE", JOINT_AR="JOINT_ENTREE_AR", ECHANGEUR="ECHANGEUR_HUILE", BOUCHON="BOUCHON_HUILE", RACCORDS="RACCORDS_SUPERIEURS", DETECTEUR="DETECTEUR_LIMAILLE", GRILLE="GRILLE_ENTREE")
AV = {}
for m, n in re.findall(r"([A-Z][A-Z0-9_]+) (\d+)", re.sub(r"CLOISON_MOTEUR_1/2/3 6996/6412/6116", "CLOISON_MOTEUR_1 6996, CLOISON_MOTEUR_2 6412, CLOISON_MOTEUR_3 6116", a)): AV[AL.get(m, m)] = int(n)
EX = {m: int(n) for m, n in re.findall(r"([A-Z][A-Z0-9_]+) (\d+)/\d+", b)}
D, E = AT.tout(); AP = {m: len(AT.triangles(p)[0]) for m, p in D.items()}
try:
    import compte_vus as CV; VU = {m: v[0] for m, v in CV.N.items()}
except Exception as e: VU = {}
FO = {}
for al, mod, f, n in AT.LISTE:
    ff = getattr(mod, f, None)
    for m in (n if isinstance(n, tuple) else (n,)): FO[m] = (f, re.sub(r"\s+", " ", (getattr(ff, "__doc__", "") or "")).split(" : ")[0][:0] or re.sub(r"\s+", " ", (getattr(ff, "__doc__", "") or "").strip()))
G = [m for m in sorted(set(AT.MIENNES) | {"JOINT_ENTREE_AV"}, key=lambda m: -max(AV.get(m, 0), AP.get(m, 0))) if m in AV or m in AP]
L = ["| Pièce | Source avant | Source après | Export avant | Export après |", "|---|---|---|---|---|"]
for m in G: L.append("| %s | %s | %s | %s | %s |" % (m, AV.get(m, "—"), AP.get(m, "supprimée" if m not in ("ANNEAU_FIXATION", "CONDUIT_ECHAPPEMENT") else "inchangée"), EX.get(m, "0"), VU.get(m, "—" if m in AP else "0")))
L += ["", "| Budget | Permis | Source | Export |", "|---|---|---|---|"]
for g, (l, mx) in AT.BUDGET.items(): L.append("| %s | %d | %d | %s |" % (l.replace(" ", ", "), mx, sum(AP.get(x, 0) for x in l.split()), sum(VU.get(x, 0) for x in l.split()) or "—"))
L += ["", "| Pièce | À quoi elle sert |", "|---|---|"]
for m in G:
    if m in AP and FO.get(m, ("", ""))[1]: L.append("| %s | %s |" % (m, FO[m][1].replace("|", "/")))
open(Z + "travail/tableaux.md", "w", encoding="utf8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L)[:9000])
