"""plan.py <plan.json> <dossier images> [forme] [video=865d,877] [libre=vues.txt] [construit] [ajoute=1] [opt=cle=val;cle=val] : ecrit ou complete un plan de chaine_cm.py"""
import sys, json, os
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte"; Z = R + "/cables_moteur/travail"; E = R + "/essais/cables_moteur"; T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/"
P, D = sys.argv[1:3]; A = sys.argv[3:]; O = dict(a.split("=", 1) for a in A if "=" in a); tout = open(T + "travail/tout.txt").read().strip(); rem = open(T + "travail/remplace_liste.txt").read().strip(); L = json.load(open(P)) if O.get("ajoute") and os.path.exists(P) else []; os.makedirs(T + "images/" + D, exist_ok=True); op = [x for x in O.get("opt", "").split("|") if x]; ctx = O.get("ctx", E + "/depart.blend"); src = O.get("src", E + "/tout.blend")
for a in A:
    if a == "forme": L.append(["forme", Z + "/forme_cm.py", E + "/tout.blend", "fonction=" + tout])
    if a.startswith("video="): L.append(["video", Z + "/regarde_cm.py", src, T + "images/%s/r.png" % D, "contexte=" + ctx, "remplace=" + rem, "video=" + a[6:], "etat=capot_g:1", "passes=" + O.get("passes", "16")] + op)
    if a.startswith("libre="): L.append(["libre", Z + "/regarde_cm.py", src, T + "images/%s/l.png" % D, "contexte=" + ctx, "remplace=" + rem, "fvues=" + Z + "/" + a[6:], "etat=capot_g:1,capot_d:1", "passes=" + O.get("passes", "20"), "taille=1200x800"] + op)
    if a == "construit": L += [["env", "ATLAS=4096", "FACES=1"], ["construit", E + "/src/construire_moteur.py", E]]
open(P + ".tmp", "w").write(json.dumps(L, indent=1)); os.replace(P + ".tmp", P); print(len(L), "etapes")
