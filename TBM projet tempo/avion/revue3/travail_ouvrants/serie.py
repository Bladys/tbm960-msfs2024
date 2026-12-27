# -*- coding: utf-8 -*-
"""Serie de vues dans un seul Blender : lit demandes.jsonl ligne a ligne (on peut en ajouter pendant la marche), s'arrete apres ATTENTE s sans demande.
Reprend rendre_avion.py sans le modifier."""
import sys, json, time, os
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_ouvrants"; R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
LISTE = sys.argv[sys.argv.index("--") + 1]; ATTENTE = 8
sys.argv = [R, "--", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet", T, "-", "1600", "48"]
src = open(R, encoding="utf-8").read(); src = src[:src.index("\nOUVERT = dict(")]
G = {"__name__": "serie", "__file__": R}; exec(compile(src, R, "exec"), G); G["CHOIX"] = None; print("PRET %.0f s" % (time.time() - G["T0"]), flush=True)
def fait(v):
    G["LARGEUR"] = v.get("L", 1600); G["SC"].cycles.samples = v.get("ech", 48)
    if v.get("quoi"): G["Q"]["quoi"] = v["quoi"]
    else: G["Q"].pop("quoi", None)
    print("VUE", v["nom"], flush=True); t = time.time()
    if v.get("quoi"): pass
    elif os.path.exists(os.path.join(T, v["nom"] + ".png")): print("deja fait", v["nom"]); return
    G["vue"](v["nom"], v["centre"], v["d"], v["large"], focale=v.get("focale", 70), ratio=v.get("ratio", .7), soleil=v.get("soleil", (.75, .60, .45)), force=v.get("force", 1.0), avec_sol=bool(v.get("sol", 1)), **{k: float(x) for k, x in v.get("etat", {}).items()}); print("  %.1f s" % (time.time() - t), flush=True)
n = 0; dernier = time.time()
while time.time() - dernier < ATTENTE:
    L = [l for l in open(os.path.join(T, LISTE), encoding="utf-8").read().split("\n") if l.strip()]
    if n < len(L):
        try:
            v = json.loads(L[n]); 
            if v.get("fin"): break
            if v.get("contacts"):
                a=sys.argv; sys.argv=["contacts.py","--",T+"/contacts_seuls.txt","seuls"]; print("CONTACTS",flush=True)
                try: exec(compile(open(T+"/contacts.py",encoding="utf-8").read(),"contacts.py","exec"),{"__name__":"contacts"})
                finally: sys.argv=a
                break
            fait(v)
        except Exception as e: print("ERREUR", repr(e), L[n][:200], flush=True)
        n += 1; dernier = time.time()
    else: time.sleep(1)
print("FIN SERIE", n, flush=True)
