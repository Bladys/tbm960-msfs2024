"""28/12/2026 : roulis et lacet plus calmes (demande de l'utilisateur : « l'avion est trop vif », se rapprocher du 850). Relancable : ecrit toujours les memes valeurs.
Sources : refonte/avion (d'ou integre.py part), projet N et essai Es du cockpit ; rollPID dans pilote_auto/autopilot_conseille.cfg (lu par integre.py) et dans les deux ai.cfg. La 0.7.0 (dossier avion/) n'est pas touchee."""
import re, os, shutil
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; S = "PackageSources/SimObjects/Airplanes/"; SV = T + "refonte/retours_copie8/sauve/vol_avant_2812/"; os.makedirs(SV, exist_ok=True)
D = {"refonte": T + "refonte/avion/projet/paquet/" + S + "Rays_TBM960_Nez/common/config/", "N": T + "cockpit_d/integration/final/projet/paquet/" + S + "Rays_TBM960_Nez/common/config/", "Es": T + "cockpit_d/integration/final/essai/paquet/" + S + "Rays_TBM960_Cockpit/common/config/"}
V = {"empty_weight_roll_MOI": "10600", "empty_weight_yaw_MOI": "23700", "aileron_effectiveness": "0.85", "yaw_gyro_stability": "1.5",
     "aileron_scaling_table": "-0.785:1, -0.23:1, -0.12:0.87, 0:0.80, 0.12:0.87, 0.23:1, 0.785:1", "rudder_scaling_table": "-0.785:1, -0.30:1, -0.15:0.77, 0:0.60, 0.15:0.77, 0.30:1, 0.785:1"}
C = [(";   valeurs reglees pour que l'avion parte et s'arrete avec la meme lenteur qu'un PC-12 NGX, sur les memes impulsions de manche, de volant et de palonnier [mesure dans le jeu, 24/12/2026]",
      ";   tangage regle pour partir et s'arreter avec la meme lenteur qu'un PC-12 NGX [mesure dans le jeu, 24/12/2026] ; roulis et lacet releves le 28/12/2026, avion encore trop vif : rayon de giration d'un TBM 850 tres soigne, ramene a notre masse et a notre envergure [E, a mesurer en vol]"),
     ("toute l'autorite reste en butee [regle en vol] ; ailerons et direction : aucune correction [D defaut]", "toute l'autorite reste en butee [regle en vol] ; ailerons et direction adoucis aussi le 28/12/2026 : un manche de jeu n'a pas les 10 a 14 daN du vrai volant [O BEA 2013 p. 19] [E, a verifier en vol]"),
     ("; 0.85 : manche a fond en approche, 60 degres d'inclinaison en 2,7 s calcules ; le vrai fait 20 degres/s de moyenne, soit 3 s [O BEA 2013 p. 19]. Avant : 1.0 mesure 2,3 s, 1.15 trop vif [E, a verifier en vol]", "; 0.85 : manche a fond, de -30 a +30 degres en 2,7 s a 90 kt d'apres le calcul (2,3 s mesurees avec 1.0 le 25/12/2026) ; le vrai fait 20 degres/s de moyenne en approche, soit 3 s [O BEA 2013 p. 19] ; en croisiere le vrai roule plus vite, volant a fond [E, a verifier en vol]"),
     ("; compense le roulis perdu avec l'epaisseur et les spoilers (37 -> 30,5 degres/s manche a fond a 147 kt) ; a verifier en vol [E]", "; 0.85 : manche a fond en approche, 60 degres d'inclinaison en 2,7 s calcules ; le vrai fait 20 degres/s de moyenne, soit 3 s [O BEA 2013 p. 19]. Avant : 1.0 mesure 2,3 s, 1.15 trop vif [E, a verifier en vol]"),
     ("un manche de jeu n'a pas les 10 a 14 daN du vrai volant [O BEA 2013 p. 19] [E, a verifier en vol]", "un manche de jeu n'a pas les 10 a 14 daN du vrai volant [O BEA 2013 p. 19] ; direction pleine des 0.30, car rudder_maxangle_scalar 0.5 passe peut-etre avant la table [E, a verifier en vol]"),
     ("tous a leur valeur simulee, rien n'est supprime [regles en vol]", "rien n'est supprime [regles en vol] ; lacet 1.5 : avec plus d'inertie le nez se balancerait plus longtemps [E, a verifier en vol]")]
def ecrit(p, f, nom):
    b = open(p, "rb").read(); s = b.decode("utf-8"); crlf = "\r\n" in s; s = s.replace("\r\n", "\n"); n = f(s); q = SV + nom
    if not os.path.exists(q): shutil.copy2(p, q)
    if n != s: open(p + ".neuf", "wb").write((n.replace("\n", "\r\n") if crlf else n).encode("utf-8")); os.replace(p + ".neuf", p)
    print("%-28s %s" % (nom, "ecrit" if n != s else "deja bon"))
def vol(s):
    for k, v in V.items(): s, n = re.subn(r"(?m)^%s[ \t]*=.*$" % k, "%s = %s" % (k, v), s); assert n == 1, (k, n)
    if "28/12/2026" not in s:
        for a, b in (C[0], C[1], C[3], C[5]): assert a in s, a[:50]; s = s.replace(a, b)
    for a, b in (C[2], C[4]):
        if a in s and b not in s: s = s.replace(a, b)
        assert b in s, b[:50]
    return s
def pid(s):
    s, n = re.subn(r"(?m)^rollPID[ \t]*=.*$", "rollPID = 3.0, 0.75, 1.5, 100.0, 100.0", s); assert n == 1; return s
def cons(s):
    m = "; 28/12 : x1,5, parce que l'aileron agit moins et que l'avion est plus lourd en roulis (retours_copie8/vol/pilote_auto_roulis.py) : meme reponse calculee qu'avant ; avant : 2.0, 0.5, 1.0\n"
    return pid(s) if m in s else pid(s).replace("rollPID = 3.0", m + "rollPID = 3.0")
if __name__ == "__main__":
    for d, p in D.items(): ecrit(p + "flight_model.cfg", vol, d + "_flight_model.cfg")
    for d in ("N", "Es"): ecrit(D[d] + "ai.cfg", pid, d + "_ai.cfg")
    ecrit(T + "cockpit_d/pilote_auto/autopilot_conseille.cfg", cons, "autopilot_conseille.cfg")
