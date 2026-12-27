# -*- coding: utf-8 -*-
"""Pour l'integrateur : applique a un dossier de sources les trois correctifs communs proposes par le module vitrage (essayes et compares aux photos ; planche vues/avant_apres.jpg).
python appliquer_correctifs.py <dossier des sources>        (par exemple W/fuselage/final/src). Relancable sans effet double ; les fichiers d'origine sont gardes a cote en .avant_vitrage
1. cotes_fuselage.py : PARE_BRISE = pare_brise_corrige2.json (contour releve sur le 960 N960TB, le 980 et N330KT) ;
2. verriere.npz <- verriere_propose_lissee.npz (creux de l'axe comble, couture basse lissee, puis lisser_verriere.py deja passe avec 1,6 po : ne pas le repasser) ;
3. pieces_fus_peau.py et tolerie.py : un point de la peau tombe sur la couture a x = 0, et les bouts du pli sont marques (plus de fente ni d'ombre en V au raccord des deux flancs)."""
import sys, os, json, re, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]


def ecrit(nom, f):
    p = os.path.join(D, nom); s = open(p, encoding="utf-8", newline="").read(); t = f(s)
    if t == s: print(nom, ": deja corrige"); return
    if not os.path.exists(p + ".avant_vitrage"): shutil.copy2(p, p + ".avant_vitrage")
    open(p, "w", encoding="utf-8", newline="").write(t); print(nom, ": corrige")


def contour(s):
    P = json.load(open(os.path.join(ICI, "pare_brise_corrige2.json"))); i = s.index("PARE_BRISE = ["); j = s.index("]", i); nl = "\r\n" if "\r\n" in s else "\n"; q = ["(%g, %g, %g)" % tuple(p) for p in P]
    return s[:i] + "PARE_BRISE = [" + ("," + nl + "              ").join(", ".join(q[k:k + 8]) for k in range(0, len(q), 8)) + s[j:]


def peau(s):
    if "[float(S.a_couture(0.0))]" in s: return s
    assert s.count(", [], 2.8)") == 1, "ligne « _pas_a(..., [], 2.8) » de contour_panneau introuvable"; return s.replace(", [], 2.8)", ", [float(S.a_couture(0.0))], 2.8)")


def tolerie(s):
    if "bouts des pliures" in s: return s
    a = "    return V, T, b, pl"; assert s.count(a) == 1, "fin de triangule introuvable"; nl = "\r\n" if "\r\n" in s else "\n"
    return s.replace(a, "    if L and len(V) > 1500:                       # bouts des pliures et des aretes : les points du contour tout proches appartiennent aussi au pli" + nl + "        bo = np.array(b[0]); ex = np.array([l[i] for l in L for i in (0, -1)]); pl[bo[np.linalg.norm(V[bo][:, None] - ex[None], axis=2).min(1) < .32]] = True" + nl + a)


ecrit("cotes_fuselage.py", contour); ecrit("pieces_fus_peau.py", peau); ecrit("tolerie.py", tolerie); a, b = os.path.join(ICI, "verriere_propose_lissee.npz"), os.path.join(D, "verriere.npz")
if open(a, "rb").read() == open(b, "rb").read(): print("verriere.npz : deja corrige")
else:
    if not os.path.exists(b + ".avant_vitrage"): shutil.copy2(b, b + ".avant_vitrage")
    shutil.copyfile(a, b); print("verriere.npz : remplace")      # date du jour : tolerie refait developpement.npz tout seul
