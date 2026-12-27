# plusieurs vues libres en un seul lancement, avec les reglages de voir.py (essai, hors livraison)
# bl gros_plans.py <blend> <dossier> <liste.json> [cle=valeur ...] ; liste : [{nom, centre, dir, large, ratio?, focale?, etat?}]
import sys, os, json
i = sys.argv.index("--") + 1; BL_, OUT_, LISTE = sys.argv[i:i + 3]; RESTE = sys.argv[i + 3:]
CO = next(p for p in os.environ.get("PYTHONPATH", "").split(";") if os.path.exists(os.path.join(p, "voir.py"))) if os.environ.get("PYTHONPATH") else None
sys.argv = sys.argv[:i] + [BL_, OUT_] + RESTE
f = os.path.join(CO, "voir.py"); g = {"__file__": f, "__name__": "voir"}; exec(compile(open(f, encoding="utf-8").read(), f, "exec"), g)
for q in json.load(open(LISTE, encoding="utf-8")):
    g["pose"](g["K"].lit(q.get("etat", ""))); g["vue"](q["nom"], q["centre"], q["dir"], float(q["large"]), q.get("focale"), q.get("ratio"))
