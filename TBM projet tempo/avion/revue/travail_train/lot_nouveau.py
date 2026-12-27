# -*- coding: utf-8 -*-
# toutes mes vues restantes, par ordre d'interet, en un seul lancement ; chaque vue n'est faite qu'une fois
import sys, json, os, time
T_ = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
os.makedirs(T_ + "pris", exist_ok=True); T00 = time.time()
ORDRE = "d33_bord_g d34_bord_g_ar d35_bord_d d24_charniere_ar d04_face d05_34g d08_contact d13_phare d30_jante_g d31_jante_d d14_video650 d10_dessous d11_vers_arriere d12_vers_avant q_c2_025 q_c3_025 q_c2_000 d21_direction_g d22_direction_d d19_braq_g d20_braq_d d36_dedans_g d37_dedans_d d38_nez_portes d27_moteur_ouvert d01_ferme d03_fente d02_bord_avant d17_compas d18_compas_arriere d26_chrome d25_charniere_mil d23_bords d15_dessous_droite d16_dessous_gauche d06_droite d07_arriere d32_pneu_face".split()
V_ = {}
for k_ in (2, 3, 4, 5, 6, 7):
    p_ = T_ + "lot%d.json" % k_
    if os.path.exists(p_):
        for e_ in json.load(open(p_, encoding="utf-8")): V_[e_["nom"]] = e_
reste = lambda: [n_ for n_ in ORDRE + [m_ for m_ in V_ if m_ not in ORDRE] if n_ in V_ and not os.path.exists(T_ + "pris/" + n_) and not os.path.exists(T_ + n_ + ".png")]
if not reste(): print("RIEN A FAIRE", flush=True); os._exit(0)
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
t = open(SRC, encoding="utf-8").read()
i = t.index('OUVERT = dict(PORTE_CABINE=100')
exec(compile(t[:i], SRC, "exec"), globals())
CHOIX = None; LIMITE = 330
while reste() and time.time() - T00 < LIMITE:
    nom = reste()[0]
    try: os.mkdir(T_ + "pris/" + nom)
    except FileExistsError: continue
    v = dict(V_[nom]); LARGEUR = int(v.pop("px", 1400)); SC.cycles.samples = int(v.pop("ech", 34))
    q = v.pop("quoi", None)
    if q: Q["quoi"] = q
    elif "quoi" in Q: del Q["quoi"]
    if q: print("VUE", nom, flush=True)
    et = v.pop("etat", {}); c = v.pop("centre"); d = v.pop("dir"); lg = v.pop("large")
    kw = {k: v[k] for k in ("focale", "ratio", "force", "ouvert", "avec_sol") if k in v}
    if "soleil" in v: kw["soleil"] = tuple(v["soleil"])
    try: vue(nom, tuple(c), tuple(d), lg, **kw, **et)
    except Exception as e: print("ERREUR", nom, e, flush=True)
try:
    if not os.path.exists(T_ + "coupes.json"): os.mkdir(T_ + "pris/coupes"); exec(compile(open(T_ + "coupes.py", encoding="utf-8").read(), "coupes", "exec"), globals())
except FileExistsError: pass
print("LOT FINI %.0f s, reste %d" % (time.time() - T00, len(reste())), flush=True)
