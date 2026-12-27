"""table_md.py : tableaux du compte rendu, piece par piece (triangles et sommets avant et apres), depuis les mesures de depart et la derniere mesure. Rangement : zone, puis triangles."""
import json, sys, collections
R = "refonte/"; L = lambda f: json.load(open(R + f, encoding="utf-8")); A = {**L("escalier_coffre/avant/mesure_escalier_coffre.json"), **L("escalier_coffre/avant/mesure_issue.json")}; N = {**L(sys.argv[1]), **L(sys.argv[2])}
g = lambda n: "Issue de secours" if n.startswith(("ISSUE", "ETIQUETTE_ISSUE")) else "Prise de parc" if n.startswith(("GPU", "ETIQUETTE_GPU")) else "Coffre avant" if "SOUTE" in n or "COFFRE" in n else "Marchepied du pilote" if n.startswith(("MP_", "ETIQUETTE_MP")) else "Autres pièces du module coffre" if (N.get(n) or A[n])["module"] == "coffre" else "Escalier et rampe"
Z = collections.defaultdict(list)
for n in {**A, **N}: a, b = A.get(n), N.get(n); Z[g(n)].append((n, a, b))
f = lambda x, k: "" if x is None else str(x[k]); T = [0] * 4
for z in ("Escalier et rampe", "Marchepied du pilote", "Coffre avant", "Prise de parc", "Autres pièces du module coffre", "Issue de secours"):
    print("\n**%s**\n\n| Pièce | Planche | Triangles avant | Triangles après | Sommets avant | Sommets après |\n|---|---|---|---|---|---|" % z); S = [0] * 4
    for n, a, b in sorted(Z[z], key=lambda t: -((t[2] or t[1])["tri"])):
        if (a or b).get("atlas") == "E" and max(x["tri"] for x in (a, b) if x) < 300: S = [s + (x[k] if x else 0) for s, (x, k) in zip(S, ((a, "tri"), (b, "tri"), (a, "som"), (b, "som")))]; continue
        print("| %s | %s | %s | %s | %s | %s |" % (n, (a["atlas"] + " > " + b["atlas"]) if a and b and a["atlas"] != b["atlas"] else (b or a)["atlas"], f(a, "tri"), f(b, "tri"), f(a, "som"), f(b, "som"))); S = [s + (x[k] if x else 0) for s, (x, k) in zip(S, ((a, "tri"), (b, "tri"), (a, "som"), (b, "som")))]
    print("| **Total %s** | | **%d** | **%d** | **%d** | **%d** |" % (z.lower(), *S)); T = [x + y for x, y in zip(T, S)]
print("\nTotal des trois zones : %d triangles avant, %d après ; %d sommets avant, %d après (%.2f par triangle)." % (*T, T[3] / max(1, T[1])))
