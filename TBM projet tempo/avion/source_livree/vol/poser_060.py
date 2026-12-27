# -*- coding: utf-8 -*-
"""Pose les reglages de vol valides dans le jeu sur les fichiers du projet, commentaires compris.
python poser_060.py <reglages.json> <dossier config du projet> [sec]
Repart toujours des originaux gardes dans vol/origine_060 : on peut le relancer autant de fois que voulu. S'arrete si un commentaire attendu manque."""
import json, os, re, shutil, sys, tempfile

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import applique as ap

J, DEST = sys.argv[1:3]; SEC = "sec" in sys.argv[3:]
R = json.load(open(J, encoding="utf-8")); ORI = os.path.join(ICI, "origine_060")
g = lambda v: v if isinstance(v, str) else "%g" % v

# --- flight_model.cfg : lignes de commentaire a remplacer (texte exact -> nouveau texte)
FM = [
 ("; slug.ft2 : rayons de giration 0.38 en tangage, 0.25 en roulis, 0.39 en lacet [E]",
  "; slug.ft2 [E] : tangage et lacet recalcules piece par piece (moteur, ailes, empennage, cellule), roulis garde ; reponses verifiees en vol dans le jeu"),
 ("; train hydraulique [O PIM 7.5], qui marche sans pression simulee [E, pour la robustesse]",
  "; hydraulique sur l'avion, avec une pompe electrique [O PIM 7.5]. Ecrit 0, electrique, sur CircuitTrain : avec 1 et sans systeme hydraulique simule, la manette bougeait\n;   mais les jambes restaient ou elles etaient [mesure dans le jeu, 24/12/2026]. Avec 0 : roue avant en 5.4 s, roues principales en 10 s"),
 ("; roue avant orientable meme a l'arret [E] ; vitesses en ft/s [D page Flight Model Physics]",
  "; roue avant orientable meme a l'arret [E] ; vitesses en ft/s [D page Flight Model Physics] : braquage entier au pas, puis reduit jusqu'a la vitesse de decollage,\n;   a fond de palonnier : 0.4 g a 17 kt, 0.37 g a 25 kt, sans glisser ; demi-tour en 24 m [mesure dans le jeu]"),
 ("; 1 : la courbe du ressort suit l'exposant de chaque point (roue avant : 3) [D page Additional Flight Model Information]",
  "; 1 : la courbe du ressort suit l'exposant de chaque point [D page Additional Flight Model Information]"),
 ("; roue avant : 5.00 in d'ecrasement avion pose, 7.30 in en butee, comme l'animation TRAIN_AVANT (images 200 a 400), rapport 7.30 / 5.00 = 1.46 ;",
  "; roue avant : 5.00 in d'ecrasement avion pose, comme l'avion ; le ressort finit a 1.5 fois cette valeur, juste apres la fin de l'animation (7.30 in) ;"),
 (";   exposant 3 : l'effort en butee vaut quatre fois l'effort avion pose. Ne pas changer ces trois valeurs sans refaire l'animation",
  ";   apres un changement de ces valeurs, relancer source\\ressorts.py : il recalcule l'animation des amortisseurs et de la direction"),
 ("; roues principales : 5.20 in d'ecrasement avion pose, 6.50 in en butee, comme l'animation AMORTISSEUR_PRINCIPAL, rapport 6.50 / 5.20 = 1.25 [mesure sur photos, chrome visible] ;",
  "; roues principales : 5.20 in d'ecrasement avion pose [mesure sur photos, chrome visible], ressort jusqu'a 1.7 fois cette valeur, animation arretee a 6.50 in ;"),
 (";   exposant 4 : l'effort en butee vaut 2.9 fois l'effort avion pose. Ne pas changer ces trois valeurs sans refaire l'animation",
  ";   avant, les ressorts etaient presque en butee des l'arret : chocs secs et rebonds"),
 ("; amortissement et choc : exemple tricycle de la page Modular SimObject Merging [D]",
  "; amortissement : regle dans le jeu pour un seul rebond doux ; choc : exemple tricycle de la page Modular SimObject Merging [D]"),
 ("; braquage 20 degres au palonnier ; 28 au plus avec le freinage differentiel ou au tractage [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2]",
  "; braquage : 20 degres au palonnier, 28 au plus avec le freinage differentiel ou au tractage [O PIM 7.5]. 27 ici, car le jeu fait moins tourner l'avion que le vrai :\n;   le demi-tour mesure prend 24 m entre les bouts d'aile, comme dans le manuel [O PIM 1.2] ; 150 et 178 KIAS [O PIM 2.2]"),
 ("; envergure de l'empennage [O TCDS] ; surfaces, position et fleche mesurees [E] ; epaisseur et calage [D exemples]",
  "; envergure de l'empennage [O TCDS] ; surfaces, position et fleche mesurees [E] ; epaisseur [D exemples] ; calage regle en vol : compensateur a zero en croisiere [D page Fine Tuning]"),
 ("; aucune liaison ailerons-direction ni volets-ailerons",
  "; sur l'avion, un ressort lie un peu ailerons et direction [O PIM 7.4] : trop faible pour etre simule, 0 ; aucune liaison entre volets et ailerons"),
 ("; livres par pied carre : debattement entier jusqu'a VA 158 kt (85), puis inversement proportionnel jusqu'a VMO 266 kt (240) [E]",
  "; livres par pied carre : part du debattement quand la vitesse augmente (30 : 94 kt, 85 : 158 kt, 240 : 266 kt). Remplace la durete du manche, qu'un manche de jeu ne rend pas ;\n;   profondeur : reglee en vol pour des reponses proches du TBM 930 du jeu et de l'avion [mesure dans le jeu] ; ailerons : 30 degres d'inclinaison a gauche a 30 a droite en 1.4 s a 170 kt"),
 ("; cale sur la croisiere maximale et la finesse maximale a 120 KIAS [O PIM 5.11 et 4.2] [E]",
  "; cale en vol dans le jeu sur la croisiere maximale, la montee et la finesse a 120 KIAS [O PIM 5.11, 5.9 et 4.2], avec induced_drag_scalar et thrust_scalar"),
 ("; haut de la plage 0.005 a 0.01 [D]",
  "; au-dessus de la plage usuelle [D] : le manuel perd beaucoup de montee train sorti [O PIM 5.9]"),
 ("; pentes de portance deduites de l'allongement de l'empennage et de la derive [D regle, E valeurs]",
  "; reglees en vol [mesure dans le jeu] : avec les valeurs theoriques (4.2 et 2.2) l'avion etait trois fois trop stable en tangage, et le jeu compte deux fois la derive\n;   (forum officiel, fil 18692)"),
 ("; tables sans exemple dans la documentation MSFS : valeurs de l'exemple public Microsoft ESP 1.0 [E]",
  "; effet de sol adouci : avec l'exemple public de Microsoft ESP, l'avion flottait trop a l'arrondi [E]"),
 ("; angle en radians : 0.25 a incidence nulle (croisiere) et 1.70 au decrochage lisse [O PIM 5.6] [E]",
  "; angle en radians : 0.25 a incidence nulle (croisiere). Le jeu ajoute la portance de l'empennage et du fuselage : la courbe est donc 0.18 plus basse que celle de l'avion,\n;   pour que l'avion entier decroche a la vitesse du manuel [O PIM 5.6, mesure dans le jeu]"),
 ("; portance ajoutee par les volets LDG, calee sur les vitesses de decrochage [O PIM 5.6] [E]",
  "; portance ajoutee par les volets LDG [O PIM 5.6] [E] ; le jeu en donne un tiers de plus [mesure] : c'est flaps-position.2 qui la ramene a la bonne valeur"),
 ("; superieur a 1 quand lift_coef_at_drag_zero n'est pas nul, plage 1.2 a 1.5 [D] ; valeur calculee [E]",
  "; plage usuelle 1.2 a 1.5 [D] ; ici 2.8, car le jeu ne rend qu'environ 40 % de la trainee induite demandee [mesure en palier, en montee et au ralenti, 24/12/2026]"),
 ("; entre 0.5 et 0.75 quand les debattements sont les vrais [D]",
  "; part du debattement qui agit vraiment ; reglee en vol avec elevator_lift_coef et les tables d'elasticite"),
 (";   0.74 en TO : cale sur les vitesses de decrochage [O PIM 5.6] [E]",
  ";   portance et trainee : reglees en vol sur les vitesses de decrochage [O PIM 5.6] et sur la montee volets sortis [O PIM 5.10] ; foyer et part a incidence nulle :\n;   assiette de finale et effet de la sortie des volets [mesure dans le jeu]"),
]
# cles neuves de flight_model.cfg : commentaire place juste avant la premiere cle du groupe
AVANT = [
 ("FLIGHT_TUNING/pitch_stability", "; amortissement des mouvements et effets de l'helice : tous a leur valeur simulee, rien n'est supprime [regles en vol]"),
]
# --- engines.cfg : commentaire de fin de ligne pour les cles changees
EN = {
 "ThrustAnglesPitchHeading.0": "; tangage (negatif : vers le bas), lacet. L'axe reel est a 3 degres vers la droite [mesure sur cinq avions], mais le jeu ne calcule pas ce qu'il compense : avec 3, l'avion tirait fort a droite ; avec 0, il tire doucement a gauche, comme le vrai",
 "beta_min": "; petit pas en vol : 19.5 officiels a 30 pouces de l'axe [O1 1.3.1], environ 18 la ou le jeu compte l'angle [E], + 2.5. Le jeu fige le calcul de l'helice des que l'angle passe sous 0 : tous les angles bas sont decales de 2.5 degres, et prop_mod_aoa_lift_delta_deg les compense",
 "minimum_on_ground_beta": "; petit pas au sol, moteur au ralenti : 168 lb de poussee, l'avion ne part pas tout seul [mesure dans le jeu] ; decale comme beta_min. Sous les 11 degres de HELICE_REGIME, pour rendre la main sans a-coup",
 "minimum_reverse_beta": "; inversion maximale : -9.3 officiels [O1 1.3.1] + 2.5, voir beta_min",
 "prop_mod_use_absorbed_torque": "; 1 : le couple vient des pales, sans quoi l'helice s'emballe ou cale en inversion [mesure dans le jeu]",
 "prop_mod_aoa_lift_delta_deg": "; portance des pales a angle nul : 4 degres calcules pour ces profils, moins les 2.5 du decalage de beta_min [E]",
 "prop_betathreshold": "; [D] seuil le plus bas permis",
 "thrust_scalar": "; cale en vol sur la montee et la vitesse maximale : le souffle de l'helice sur la cellule mange environ 7 % de la poussee dans le jeu [mesure]",
 "governor_prop_pitch_rate": "; degres/s [regle en vol] : avec 15, la valeur par defaut [D], l'helice montait a 2 142 tr/min a la remise des gaz ; 1 989 avec 20",
 "ignition_auto_type": "; allumage sur AUTO : les bougies ne travaillent qu'avec le demarreur [O PIM 7.6] ; sans cette cle, elles restaient allumees tout le temps [mesure dans le jeu]",
 "idle_fuel_flow": "; a 50 % de Ng. Le jeu relie Ng et debit par une loi logarithmique entre ces deux bouts [mesure dans le jeu, 9 points] : ils sont places pour que le debit soit juste en vol a puissance reduite",
 "high_fuel_flow": "; a 100 % de Ng ; donne 591 lb/h a plein couple au niveau de la mer, pour 593 au manuel [O1 5.11.6]. Prix de ce choix : au ralenti au sol, 80 lb/h au lieu de 147 sur un film",
 "itt_peak_temperature": "; [regle dans le jeu] avec itt_tuning_constant, pour rester sous la limite de 850 C : 829 en longue montee, 762 en palier a 5 000 ft. La jauge du jeu monte de 5 C par seconde au plus, quels que soient itt_tc et itt_maxcorrection [mesure] : l'ecran du poste calcule donc sa propre temperature, calee sur des films du vrai avion (TBM960_Ecran.js, TemperatureTurbine)",
 "itt_tuning_constant": "; 1.4 donnait 872 C en longue montee, au-dessus de la limite [mesure]",
 "egt_peak_temperature": "; [E] le jeu affiche ITT x egt_peak / itt_peak [mesure] : environ 0.8 fois l'ITT, en Rankine",
 "fuel_flow_controller_p": "; [regle en vol] le defaut 0.01 vise un moteur de 35 a 50 lb/h ; revenir vers 0.05 si Ng oscille",
}


def neuf_en(t):
    a = "; Limiteur de regime par le carburant : absent, donc inactif [D]. L'avion reel limite l'helice a 1 900 tr/min en inversion [O1 7.6.26]."
    i = t.index(a); j = t.index("; prop_rpm_limiter_ff_governor_active_below_throttle_pos=-0.02", i); j = t.index("\n", j)
    L = "; Limiteur de regime par le carburant. L'avion reel limite l'helice a 1 900 tr/min en inversion [O1 7.6.26] ; 1 940 et ces gains doux evitent les battements du moteur [mesure dans le jeu].\n; Position -0.02 et non 0 : a 0, le limiteur agirait aussi en descente au ralenti, helice regulee a 1 925, et couperait le carburant [E]\n"
    L += "\n".join("%s=%s" % (k, g(R["PROPELLER/" + k])) for k in ("prop_rpm_limiter_ff_governor_max_rpm", "prop_rpm_limiter_ff_governor_pid", "prop_rpm_limiter_ff_governor_active_below_throttle_pos"))
    t = t[:i] + L + t[j:]
    a = "; Format [D] : altitudes : Mach : manette :: une ligne de Ng par couple altitude-Mach. Les bornes depassent largement le possible"; i = t.index(a); j = t.index("corrected_commanded_Ne_table=", i)
    t = t[:i] + "; Format [D] : altitudes : Mach : manette :: une ligne de Ng par couple altitude-Mach. Position de la manette de -0.25 (inversion) a 1 (plein gaz). Ne pas elargir les bornes au-dela de\n;   -2000 a 50000 ft et de Mach 0 a 1 : le jeu ignore alors toute la table [mesure dans le jeu, 24/12/2026].\n" + t[j:]
    return t.replace("comme sur le film : manette 45 = couple 45, 61 = 67, 100 = 100 (en pour cent). Ralenti 58,6 ; inversion pleine 87 [E].", "mesure dans le jeu : manette 20 = couple 18, 40 = 39, 60 = 60, 80 = 80, 100 = 100 (en pour cent). Ralenti 58,6 ; inversion pleine 80,4.")


tmp = tempfile.mkdtemp(prefix="cfg060_", dir=ICI)
for f in ("flight_model.cfg", "engines.cfg", "systems.cfg"): shutil.copy2(os.path.join(ORI, f), tmp)
ap.tout(tmp, R)
lit = lambda f: open(os.path.join(tmp, f), encoding="utf-8", newline="").read().replace("\r\n", "\n")

t = lit("flight_model.cfg")
for a, b in FM: assert t.count(a) == 1, ("commentaire", t.count(a), a[:80]); t = t.replace(a, b)
for k, c in AVANT:
    k = k.split("/")[1]; m = re.search(r"(?m)^%s\s*=" % re.escape(k), t); assert m, k; t = t[:m.start()] + c + "\n" + t[m.start():]
assert "elevator_trim_neutral = 3" in t; t = t.replace("elevator_trim_neutral = ", "; compensateur au depart : assez cabre pour alleger la rotation, sans decoller tout seul avant 90 kt a la masse maximale [D page Fine Tuning]\nelevator_trim_neutral = ")
FMT = t

t = lit("engines.cfg"); L = t.split("\n")
for k, c in EN.items():
    I = [i for i, l in enumerate(L) if re.match(re.escape(k) + r"\s*=", l)]; assert len(I) == 1, (k, len(I)); i = I[0]; v = L[i].split(";")[0].rstrip().replace(" = ", "=")
    if k == "beta_min": L[i] = "%-40s %s" % (v, c)
    else: L[i] = "%-40s %s" % (v, c)
for i, l in enumerate(L):        # cles ajoutees par applique.py : meme ecriture que le reste du fichier
    m = re.match(r"([A-Za-z_0-9.]+) = ([^;]*)$", l)
    if m and not l.lstrip().startswith(";"): L[i] = m.group(1) + "=" + m.group(2)
t = "\n".join(L); a = "; a 58,5 % de Ng, environ 21 gallons/h [E]"; assert t.count(a) == 1; t = t.replace(a, "; sans effet mesure : le jeu suit la loi entre idle_fuel_flow et high_fuel_flow [mesure dans le jeu]"); limite = [k.split("/")[1] for k in R if "rpm_limiter" in k]
L = [l for l in t.split("\n") if not (any(l.startswith(k + "=") for k in limite))]; t = neuf_en("\n".join(L))
a = "; Densite de l'air (slug/ft3) : facteur sur la consommation finale, neutre ; a regler apres mesure a 28 000 ft, valeur officielle 435 lb/h [O1 5.11.6]"; assert t.count(a) == 1
t = t.replace(a, "; Densite de l'air (slug/ft3) : facteur sur la consommation finale, cale sur les debits du manuel a pleine puissance, du niveau de la mer a 31 000 ft [O1 5.11.6].\n;   Mesure dans le jeu : 591 lb/h au sol et 435 a 28 000 ft, pour 593 et 437 au manuel. Sans effet sur la puissance [D]. A puissance reduite : 412 pour 405 a 10 000 ft et 200 kt,\n;   324 pour 299 a 150 kt, 287 pour 259 a 120 kt")
ENT = t

t = lit("systems.cfg"); a = "; [D defaut]\ntoe_brakes_scale = "; assert t.count(a) == 1
t = t.replace(a, "; 1.0 est le defaut [D], mais il freinait trois fois trop fort : ici, freinage a fond de 0.26 a 0.33 g, comme un avion de cette taille, et les freins tiennent encore\n;   l'avion a pleine puissance ; la distance d'atterrissage du manuel [O PIM 5.13] demande environ la moitie des pedales [mesure dans le jeu]\ntoe_brakes_scale = ")
a = "CircuitTrain n'est lu par aucun autre fichier"; assert t.count(a) == 1; t = t.replace(a, "le train electrique prend son courant sur CircuitTrain, par son type")
SYT = t

# --- controle : chaque reglage est bien la, avec sa valeur
F = {"flight_model.cfg": FMT, "engines.cfg": ENT, "systems.cfg": SYT}; faux = 0
for k, v in R.items():
    if k.startswith("_"): continue
    sec, nom = k.split("/", 1); f = ap.OU.get(sec, "flight_model.cfg"); m = re.fullmatch(r"(.+?)\[(\d+)\]", nom); rang = int(m.group(2)) if m else None; nom = m.group(1) if m else nom
    T = F[f]; i = T.upper().index("[" + sec.upper() + "]"); q = re.search(r"\n\s*\[", T[i + 2:]); bloc = T[i:i + 2 + q.start()] if q else T[i:]; l = re.findall(r"(?mi)^\s*" + re.escape(nom) + r"\s*=(.*)$", bloc)
    if v is None: ok = not l
    else:
        x = l[0].split("#Properties:")[-1].split(";")[0].strip() if len(l) == 1 else None; x = x if rang is None or x is None else x.split(",")[rang].strip(); ok = x is not None and (x == g(v) or x == ap.texte(v))
    if not ok: faux += 1; print("FAUX", k, v, l)
for f, T in F.items():
    for n in {l.split("=")[0].strip().lower() for l in T.split("\n") if "=" in l and not l.lstrip().startswith((";", "["))}: pass
print("%d reglages controles, %d faux" % (len(R), faux)); assert not faux
for f, T in F.items():
    d = os.path.join(DEST, f); b = T.encode("utf-8"); print(f, len(b), "octets", "(identique)" if os.path.exists(d) and open(d, "rb").read() == b else "")
    if not SEC: open(d + ".neuf", "wb").write(b); os.replace(d + ".neuf", d)
    else: open(os.path.join(ICI, "apercu_" + f), "wb").write(b)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
os.rmdir(tmp)
