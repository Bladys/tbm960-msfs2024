import json, os, shutil
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; C = W + "avion/corr/"
f = "C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/subagents/workflows/wf_e1849296-a04/journal.jsonl"
R = [json.loads(l)["result"] for l in open(f, encoding="utf-8") if json.loads(l).get("type") == "result"]; N = ["gauche", "portes", "train", "interieur", "nez", "queue"]
D = dict(cabine=[("interieur", (0, 2, 3, 4, 6, 9))],
         portes=[("gauche", (4, 9)), ("portes", (0, 4, 5, 6, 7, 8, 9)), ("interieur", (2, 4, 5))],
         queue=[("queue", (0, 1, 2, 5, 7)), ("gauche", (8,)), ("nez", (0,)), ("train", (3,))],
         capot=[("nez", (1, 2, 3, 4, 5, 6, 7, 9)), ("gauche", (2,)), ("train", (1,))],
         train=[("train", (0, 2, 4, 5)), ("nez", (8,))])
for n, L in D.items():
    d = C + n; os.makedirs(d, exist_ok=True); T = []
    for q, I in L:
        r = R[N.index(q)]
        for i in I:
            e = r["ecarts"][i]; T.append("### %s#%d  [%s, confiance %s]  %s\nOU : %s\nCONSTAT : %s\nPREUVE : %s\nCORRECTION PROPOSEE : %s\n" % (q, i, e["gravite"], e["confiance"], e["titre"], e["ou"], e["constat"], e["preuve"], e["correction"]))
    open(d + "/constats.txt", "w", encoding="utf-8").write("\n".join(T)); print(n, len(T), "constats")
    if n in ("cabine", "portes", "queue"):
        for s in ("src", "travail"): shutil.rmtree(d + "/" + s, ignore_errors=True)
        shutil.copytree(W + "avion/src", d + "/src", ignore=shutil.ignore_patterns("__pycache__")); os.makedirs(d + "/travail"); shutil.copytree(W + "avion/travail_fus/modules", d + "/travail/modules"); shutil.copytree(W + "avion/travail_fus/decors", d + "/travail/decors")
        for g in ("feux.json", "lignes.json"): shutil.copy2(W + "avion/travail_fus/" + g, d + "/travail/" + g)
