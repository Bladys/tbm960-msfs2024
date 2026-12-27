# Relecture du 23/12/2026 : applique les corrections aux deux fichiers de faits. Part des copies d'avant relecture, donc relançable.
import json, re, sys, xml.dom.minidom
sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/scripts")
import corrige_relecture_json as C
R, F = C.R, C.F
txt = open(R + "relecture/faits_msfs_technique_avant_relecture.md", encoding="utf-8", newline="").read()
av = json.load(open(C.AVANT, encoding="utf-8"))
j, reste, fixes = C.corrige()

def rem(a, b):
    global txt
    n = txt.count(a)
    assert n == 1, (n, a[:120])
    txt = txt.replace(a, b)
def apres(a, b): rem(a, a + b)

# ---------- 0.3
rem("4. L'extérieur pèse déjà **1 692 721 triangles** au niveau 0. Il reste affiché en vue de poste.",
    "4. Plafond officiel de **l'avion entier** au niveau 0, poste compris : **1 500 000 triangles et 65 matériaux**. [D:principes] Les pièces extérieures additionnées en font déjà **1 692 721** et 53, sans les ailes. Il faut alléger l'extérieur avant d'ajouter le poste (1.7).")
rem("Les disjoncteurs n'en ont pas : poussoir à deux états et réglage `ASOBO_Line_Breaker_Settings_Config`.",
    "Les disjoncteurs n'en ont pas : poussoir à deux états et réglage `ASOBO_Line_Breaker_Settings_Config`. **Les noms de positions sont imposés par le réglage du kit** (2.9).")
# ---------- 1.1, 1.3, 1.6
rem("| **Total** | **1 692 721**, 53 matériaux, sans les ailes |", "| **Total** | **1 692 721**, 53 matériaux, sans les ailes : plus que le plafond officiel de l'avion entier (1.7) |")
rem("| `always_execute_associate_js` | défaut 0 | 1 pour la pièce des écrans |",
    "| `always_execute_associate_js` | officiellement **retiré en 2024** [D:obsoletes] [D:notes], mais encore écrit dans la page des instruments fournis [D:pieces] | 1 pour la pièce des écrans : cela ne coûte rien, mais c'est sans doute ignoré. Garder aussi cette pièce affichée : `attach_to_model_minsize=0`, dernier seuil à 0 [E] |")
rem("- Un modèle au-dessus de sa limite **n'est pas dessiné**, à l'intérieur aussi. [F 13383 usager] Il faut",
    "- Un niveau qui a trop de sommets pour sa taille à l'écran est **sauté** : le simulateur prend le suivant. [D:principes] Si tous dépassent, le modèle **n'est pas dessiné**, à l'intérieur aussi. [F 13383 usager] Il faut")
apres("le dernier à 500 sommets au plus. [F 13383 usager]",
      "\n- **Notre fuselage** a 599 359 sommets au niveau 0. [M] D'après ce tableau, ce niveau ne s'affiche qu'à partir d'environ 110 % de l'écran en Ultra, 155 % en Haute, 219 % en Moyenne et 310 % en Basse. [E, calculé] Le niveau 1 ne garde que 15 % des triangles (environ 50 % conseillés [D:principes]) : le changement risque de se voir. [E]")
# ---------- 1.7
nb = lambda v: format(v, ",").replace(",", " ")
lignes = "\n".join("| x%d | %d %%%s | %s | %d | %s | %s%s |" % (n, t, " et plus" if n == 0 else "", ("**%s**" if n == 0 else "%s") % nb(tri), m, "0 ou 1" if n == 6 else x, nb(s), ", davantage si le seuil dépasse 100 %" if n == 0 else "") for n, t, tri, m, x, s in C.NIVEAUX)
total = 1692721 + 200000
assert (round(1692721 / 15000), round(total / 15000)) == (113, 126)
rem("**Limites de l'analyseur du simulateur, avion entier, tout ce qui est à l'écran** [D:profil] :",
    "**Avion entier : plafond officiel par niveau** [D:principes] — poste, cabine, pièces attachées, livrée, givre, saleté, matériel de piste et pièces de visite compris :\n\n"
    "| Niveau | Taille à l'écran | Triangles | Matériaux | Textures | Sommets (limite dure) |\n|---|---|---|---|---|---|\n" + lignes + "\n\n"
    "- C'est un maximum, pas une cible : rester bien en dessous. Il est le même pour toutes les tailles d'avion. [D:principes]\n"
    "- Il s'applique à ce que le simulateur charge **en même temps** : les pièces éloignées sont à un niveau plus bas. Le DA62 officiel compte 1 133 429 polygones dans le modeleur et 704 450 affichés, vu du bout de l'aile. [D:principes]\n\n"
    "**Où en est notre avion, tous les niveaux 0 additionnés** (le pire cas) :\n\n"
    "| | Triangles | Part du plafond | Matériaux (65 au plus) |\n|---|---|---|---|\n"
    "| Extérieur actuel, sans les ailes [M] | 1 692 721 | 113 % | 53 |\n"
    "| Avec le poste proposé en 8.2 [E] | " + nb(total) + " | 126 % | 69 à 71 |\n\n"
    "- **À faire avant le poste** : retirer environ 400 000 triangles à l'extérieur, plus le poids des ailes, et partager des matériaux. [E]\n"
    "- Première piste : le moteur (561 573), invisible capot fermé. Un modèle léger capot fermé, le modèle complet capot ouvert. [E] Ensuite le fuselage : la cabine simplifiée `CABINE_*` (118 298) partira de toute façon avec le vrai poste. [E]\n"
    "- La vraie mesure se fait dans le simulateur, avec l'analyseur ci-dessous, au poste et de près dehors. Elle n'a jamais été faite. [E]\n\n"
    "**Limites de l'analyseur du simulateur, avion entier, tout ce qui est à l'écran** [D:profil] :")
rem("- Le paquet actuel fait déjà 945 Mo sur le disque. [M] Il faut", "- Le paquet actuel fait déjà 945 Mo sur le disque, toutes données comprises. [M] La part des textures n'est pas isolée : additionner les fichiers `.ktx2`. Il faut")
# ---------- 2.2, 2.3
rem("qu'un seul jeu tout prêt : `ASOBO_CLOSED_OPEN_Settings`. [K, recherche dans tout `Asobo_EX1`] Il faut donc écrire les nôtres : `TBM_OFF_ON_Settings`, `TBM_OFF_AUTO_ON_Settings`, `TBM_OFF_BATT_GPU_Settings`, etc.",
    "qu'un seul jeu tout prêt : `ASOBO_CLOSED_OPEN_Settings`, qui ne sert qu'aux gardes. [K, recherche dans tout `Asobo_EX1`] Il faut donc écrire les nôtres (liste en 2.15) : `TBM_OFF_ON_Settings`, `TBM_OFF_ON_AUTO_Settings`, `TBM_OFF_BATT_GPU_Settings`, etc.")
apres("Deux fonctions distinctes : les **positions** (`GET_SETTINGS`) et l'**effet** (`GET_SETTINGS_CONFIG`). [D:mb-poste] [D:mb-reglages]\n",
    "\n**Règle à ne pas oublier : la liste doit employer les noms que le réglage du kit connaît.** [K, lu dans le code] Un réglage ne contient `POS_<NOM>_CODE` et `POS_<NOM>_CHECK` que pour ses propres noms (tableau en 2.9). Avec un autre nom, la position **ne commande rien** ; la pièce peut même revenir seule en arrière. [E]\n\n"
    "- Pour montrer la vraie gravure : garder le nom du kit et ajouter une info-bulle, `POS_<NOM>_TOOLTIP_CODE` = `'ARM/OFF'` ou `POS_<NOM>_TOOLTIP_ID`. [K:Interaction_ParametersFn.xml] Sans elle, le texte cherché est `@TT_Package.STATE.<NOM>` : il n'existe pas pour nos noms à nous (ISOLE, SECOURS, DEPLOY…).\n"
    "- **Sans liste, un `Switch`, un `Knob` ou un `Lever` devient un axe continu**, sans positions. [K:Interaction_ParametersFn.xml] Un décor à deux états a donc besoin d'une liste, lui aussi.\n"
    "- Manche à 4 directions : pas de liste. Ses positions sont fixes : `NEUTRAL`, `UP`, `DN`, `L`, `R`. [K]\n"
    "- Poussoir (`Button`) : avec `GET_SETTINGS`, chaque appui passe à la position suivante. C'est ce qu'il faut aux touches du pilote automatique. Pour une action tant que le doigt appuie : `ON_EVENT` et `ON_RELEASE`. [K:Interaction_ParametersFn.xml]\n"
    "- `GET_SETTINGS_CONFIG` prend le nom entier de la fonction, `_Parameters` compris s'il y est. [K:Common_ParametersFn.xml] Un exemple de la page officielle l'oublie. [D:mb-reglages] C'est aussi la bonne balise pour un `Button` : `ASOBO_Auto_Define_XStates_Variant_Helper`, appelé par les fonctions du pilote automatique, a un cas prévu pour lui. [K:Interaction_Helpers.xml] Il existe une seconde balise, `GET_CONFIG_PARAMETERS`, employée par la page officielle pour une molette sans fin. [D:mb-poste]\n\nAutres règles :\n")
rem("Le cran sert pour « tirer puis tourner » : génératrice ST-BY, sélecteur de carburant OFF, BLEED OFF/RST. [E]",
    "Le cran sert pour « tirer puis tourner » : génératrice ST-BY, sélecteur de carburant OFF, BLEED OFF/RST. [E] **Exception : une commande à deux positions devient une simple bascule, sans cran.** [K:InputEvent_ParametersFn.xml] Pour BLEED, faire comme la manette du train du kit : `USE_SIMPLE_TOGGLE_INTERACTION` = `False` [K:Landing_Interactions.xml], puis les crans. À essayer. [E]")
# ---------- 2.9
rem("| Démarrage | `ASOBO_Engine_Starter_Momentary_Settings_Config`, `ASOBO_Ignition_Off_Auto_On_Settings_Config_Parameters` (OFF, AUTO, ON) |",
    "| Démarrage | `ASOBO_Engine_Starter_Settings_Config`, `ASOBO_Engine_Starter_Held_Settings_Config`, `ASOBO_Engine_Starter_Momentary_Settings_Config` (poussoir seulement), `ASOBO_Ignition_Off_Auto_On_Settings_Config_Parameters` |")
rem("| Volets, compensateurs | `ASOBO_Flaps_Settings_Config`,", "| Volets, compensateurs | `ASOBO_Flaps_States_Settings_Config`, `ASOBO_Flaps_Settings_Config`,")
rem("`ASOBO_LONGITUDINAL_LATERAL_Incremental_TRIM_Settings_Config` |", "`ASOBO_LONGITUDINAL_LATERAL_Incremental_TRIM_Settings_Config` ; brique pour deux axes au choix : `ASOBO_Increment_TRIM_Axis_Settings_Positions` |")
rem("`…_Leveler_…` ; `ASOBO_AP_Trim_Disconnect_Settings_Config` |", "`…_Leveler_…` ; `ASOBO_AP_Trim_Disconnect_Settings_Config` (piège, voir plus bas) |")
def noms(p): return ", ".join(p).replace("<degrés>", "des nombres").replace("<noms libres>", "noms libres") or "—"
t = "\n".join("| %s | %s | %s |" % (", ".join("`%s`" % x for x in r), noms(p), n) for r, p, n in C.POSITIONS)
apres("Position **ON = tiré** (circuit coupé), **OFF = enfoncé** (circuit alimenté).\n",
    "\n**Positions imposées par chaque réglage** [K, relevé dans le code à la relecture] :\n\n| Réglage | Noms reconnus | À savoir |\n|---|---|---|\n" + t + "\n"
    "| Feux, `ASOBO_<TYPE>_Light_State_Settings_Config` ; modes du pilote automatique, `ASOBO_Autopilot_…_Config_Parameters` | OFF, ON | |\n"
    "| Intensité d'éclairage, température, volume, manette des gaz | — | continus : pas de liste |\n\n"
    "**Quatre pièges lus dans le code** [K] :\n\n"
    "- **AP/TRIM DISC** : la position OFF de `ASOBO_AP_Trim_Disconnect_Settings_Config` envoie `K:AUTOPILOT_ON` : **revenir à OFF rebrancherait le pilote automatique**. Écrire `ON_EVENT` et `ON_RELEASE` nous-mêmes, exemple en 2.13. [K:Autopilot_Interactions.xml, Autopilot_ParametersFn.xml]\n"
    "- **Compensateurs électriques** : les réglages ne font qu'appeler `B:PROCEDURE_ELEVATOR_Trim_Increment` et ses sœurs. Il faut créer les procédures avec `ASOBO_Procedure_Template`, `PROCEDURE_ID` = `Elevator_Trim`, `Rudder_Trim`, `Aileron_Trim`. Sans elles, rien ne bouge. L'écriture diffère (`ELEVATOR`, `Elevator`) : à essayer tôt. Vitesse : `INCREMENT_PER_SECOND_DEGREES`, 1 d'origine. [K:Handling_Interactions.xml]\n"
    "- **Balise de détresse** : le réglage appelle `ASOBO_Watch_SimVar_Helper`, nom absent du kit ; le vrai est `ASOBO_Watch_Simvar_Helper`. Les interrupteurs du poste et de la balise risquent de ne pas se suivre. Remède : notre propre surveillance de `ELT ACTIVATED`. [K:Safety_Interactions.xml]\n"
    "- **Rhéostats** : `HAS_AUTHORITY_OVER_SWITCH_STATE` vaut `False` d'origine. Le rhéostat règle alors la luminosité sans allumer le feu. Mettre `True` quand aucun interrupteur ne l'allume : PANEL et l'éclairage de secours. [K:Lighting_Interactions.xml]\n")
# ---------- 2.13
rem("  <LIGHT_POTENTIOMETER>3</LIGHT_POTENTIOMETER>\n", "  <LIGHT_POTENTIOMETER>3</LIGHT_POTENTIOMETER>\n  <HAS_AUTHORITY_OVER_SWITCH_STATE>True</HAS_AUTHORITY_OVER_SWITCH_STATE>\n")
rem("<GET_SETTINGS>TBM_STBY_DEPLOY_Settings</GET_SETTINGS>", "<GET_SETTINGS>TBM_DEPLOY_STBY_Settings</GET_SETTINGS>")
EX = """
<!-- Noms du kit, gravure de l'avion en info-bulle (SUP-022, EXT-016) -->
<ParametersFn Name="TBM_ARM_ON_Settings">
  <ReturnParameters>
    <UseParametersFn Name="ASOBO_Auto_Define_Positions_And_Tooltips_Helper">
      <POS_0>ARMED</POS_0><POS_1>ON</POS_1>
      <POS_ARMED_TOOLTIP_CODE>'ARM/OFF'</POS_ARMED_TOOLTIP_CODE>
    </UseParametersFn>
  </ReturnParameters>
</ParametersFn>

<!-- Pompe AUX BP à trois positions (SUP-017) : le réglage du kit n'a pas d'AUTO, et la variable du simulateur
     ne dit que oui ou non. La position du levier est donc gardée dans une variable à nous -->
<ParametersFn Name="TBM_Pompe_AuxBP_Settings_Config">
  <ReturnParameters>
    <UseParametersFn Name="ASOBO_Auto_Define_XStates_Variant_Helper"/>
    <UseParametersFn Name="ASOBO_Watch_LocalVar_Helper">
      <LOCAL_VAR>TBM960_AUX_BP</LOCAL_VAR><VAR_SCOPE>L:1</VAR_SCOPE>
    </UseParametersFn>
    <POS_OFF_CHECK>(L:1:TBM960_AUX_BP) 0 ==</POS_OFF_CHECK>
    <POS_ON_CHECK>(L:1:TBM960_AUX_BP) 1 ==</POS_ON_CHECK>
    <POS_AUTO_CHECK>(L:1:TBM960_AUX_BP) 2 ==</POS_AUTO_CHECK>
    <POS_OFF_CODE>0 (&gt;L:1:TBM960_AUX_BP) 0 #PUMP_ID# (&gt;K:2:FUELSYSTEM_PUMP_SET)</POS_OFF_CODE>
    <POS_ON_CODE>1 (&gt;L:1:TBM960_AUX_BP) 1 #PUMP_ID# (&gt;K:2:FUELSYSTEM_PUMP_SET)</POS_ON_CODE>
    <POS_AUTO_CODE>2 (&gt;L:1:TBM960_AUX_BP) 2 #PUMP_ID# (&gt;K:2:FUELSYSTEM_PUMP_SET)</POS_AUTO_CODE>
  </ReturnParameters>
</ParametersFn>

<!-- Compensateurs au volant (VOL-002) : profondeur en haut et en bas, direction à gauche et à droite -->
<ParametersFn Name="TBM_Trim_Volant_Settings_Config">
  <ReturnParameters>
    <UseParametersFn Name="ASOBO_Increment_TRIM_Axis_Settings_Positions">
      <TRIM_Y_AXIS_TYPE>ELEVATOR</TRIM_Y_AXIS_TYPE>
      <TRIM_X_AXIS_TYPE>RUDDER</TRIM_X_AXIS_TYPE>
    </UseParametersFn>
  </ReturnParameters>
</ParametersFn>
<UseTemplate Name="ASOBO_Procedure_Template"><PROCEDURE_ID>Elevator_Trim</PROCEDURE_ID></UseTemplate>
<UseTemplate Name="ASOBO_Procedure_Template"><PROCEDURE_ID>Rudder_Trim</PROCEDURE_ID></UseTemplate>

<!-- AP/TRIM DISC (VOL-003) : compensateurs coupés tant que le doigt appuie, pilote automatique coupé pour de bon -->
<UseTemplate Name="ASOBO_CT_Button_Template">
  <IN_BASE_NAME>VOLANT_G_AP_TRIM_DISC</IN_BASE_NAME>
  <IE_TYPE>AUTOPILOT</IE_TYPE><IE_NAME>AP_TRIM_DISC_1</IE_NAME>
  <ON_EVENT>(&gt;K:AUTOPILOT_OFF) (&gt;H:Generic_Autopilot_Disc) 0 (&gt;K:AUTO_THROTTLE_DISCONNECT) 1 (&gt;K:ELEVATOR_TRIM_DISABLED_SET) 1 (&gt;K:AILERON_TRIM_DISABLED_SET) 1 (&gt;K:RUDDER_TRIM_DISABLED_SET)</ON_EVENT>
  <ON_RELEASE>0 (&gt;K:ELEVATOR_TRIM_DISABLED_SET) 0 (&gt;K:AILERON_TRIM_DISABLED_SET) 0 (&gt;K:RUDDER_TRIM_DISABLED_SET)</ON_RELEASE>
</UseTemplate>
"""
a = "      <ON_EVENT>(&gt;H:AS3000_PFD_1_BARO_PUSH)</ON_EVENT>\n    </SaveParameters>\n  </UseParametersFn>\n</UseTemplate>\n"
apres(a, EX)
# ---------- 2.14
rem("et que chaque événement `K:` existe dans la documentation : **aucun nom absent**. [K]",
    "et que chaque événement `K:` existe dans la documentation : **aucun nom absent**. [K] **Relu le même jour** : positions, variables et effet de chaque réglage relus dans le code du kit. Les corrections sont faites par `scripts/corrige_relecture.py` et décrites dans `relecture_technique.md`. Ne pas relancer `attribue_gabarits.py` ni `fabrique_final.py` sans les reporter.")
cel = lambda s: str(s).replace("|", "/").replace("\n", " ")
court = lambda g: g.replace("ASOBO_CT_", "").replace("ASOBO_IT_HANDLING_", "").replace("ASOBO_GT_", "").replace("ASOBO_", "").replace("_Template", "")
def ligne(x):
    g = x["gravure"] + (" ×%s" % x["nombre"] if x["nombre"] not in (1, "1", None) else "") + (" (avant MOD)" if "avant" in (x["planche"] or "") else "")
    return "| %s | %s | %s | %s | %s | %s |" % (x["code"], cel(g), court(x["gabarit"]), "`%s`" % x["reglage_du_kit"] if x["reglage_du_kit"] else "—", cel(x["evenement_ou_variable"]), x["niveau"])
def decor(l):
    g = {}
    for x in l: g.setdefault(court(x["gabarit"]), []).append(x["code"])
    return "Décor animé : " + " ; ".join("%s : %s" % (k, ", ".join(v)) for k, v in g.items()) + "."
change = 0
for x, y in zip(av["commandes"], j["commandes"]):
    assert x["code"] == y["code"]
    if x["niveau"] != "decor" and ligne(x) != ligne(y): rem(ligne(x), ligne(y)); change += 1
mods = []
for x in av["commandes"]:
    if x["module"] not in mods: mods.append(x["module"])
for m in mods:
    a, b = [decor([x for x in d["commandes"] if x["module"] == m and x["niveau"] == "decor"]) for d in (av, j)]
    if a != b: rem(a, b); change += 1
print("lignes de 2.14 changées :", change)
sans = "\n".join("| %s | %s | %s | %s |" % (t, ", ".join(l.split() if l else fixes), p, n) for g, t, l, p, n in C.SANS)
rem("### 2.15 Jeux de positions à écrire\n",
    "**Éléments de l'inventaire hors de l'attribution** — 67 codes sur 354 ; les autres sont 195 commandes et 92 codes de disjoncteurs, options comprises (EXT-013 en couvre deux). Les trois premières lignes (sept codes) sont de vraies commandes, oubliées au premier passage. Gabarits proposés [E], noms contrôlés [K] :\n\n"
    "| Élément | Codes | Gabarit proposé | À savoir |\n|---|---|---|---|\n" + sans + "\n\n"
    "Boutons doubles des tablettes (CEN-033, CEN-037) : deux `ASOBO_CT_Knob_Infinite_Template` concentriques, plus `ASOBO_Add_Button_Helper`. [E]\n\n### 2.15 Jeux de positions à écrire\n")
# ---------- 2.15
i, k = txt.index("| Nom proposé | POS_0, POS_1… | Commandes | À savoir |"), txt.index("\n\n---\n\n## 3.")
fin = "27 jeux à écrire. Le train, le frein de parc, les volets et la poignée de sortie prennent les positions de leur réglage du kit : `UP` et `DOWN`, `RELEASED` et `ON`, crans des volets, `OFF` et `ON`. [K]"
assert txt[i:k].endswith(fin)
jx = j["jeux_de_positions"]
txt = txt[:i] + "| Nom proposé | POS_0, POS_1… | Noms | Commandes | À savoir |\n|---|---|---|---|---|\n" + "\n".join(
    "| `%s` | %s | %s | %s | %s |" % (x["nom"], ", ".join(x["positions"]), "du kit" if x["noms_du_kit"] else "à nous", ", ".join(x["commandes"]), x["a_savoir"]) for x in jx) + (
    "\n\n**%d jeux à écrire, tous.** « Du kit » : noms imposés par le réglage de 2.9, à ne pas changer. « À nous » : noms libres, mais il faut alors écrire l'effet (`POS_<NOM>_CODE`, `POS_<NOM>_CHECK`) ou garder l'état dans `VAR_NAME`. [K] Les deux interrupteurs de la planche d'avant MOD (GAU-004, GAU-013) n'ont pas de liste : ils ne sont pas à construire." % len(jx)) + txt[k:]
# ---------- 4.1
rem("- La pièce des écrans : `always_execute_associate_js=1`. [D:attach]", "- La pièce des écrans doit rester affichée : `always_execute_associate_js=1` est sans doute ignoré en 2024 (1.3). [D:obsoletes] [E]")
# ---------- 7.1
apres("| Deux commandes identiques partent ensemble | `IE_NAME_UID` | [F 14633 équipe] |\n",
    "| Un interrupteur n'agit pas dans une position, ou revient seul | sa liste emploie un nom que le réglage du kit ne connaît pas : tableau de 2.9 | [K] |\n"
    "| Un interrupteur glisse au lieu de claquer | il n'a pas de liste `GET_SETTINGS` | [K] |\n"
    "| Le pilote automatique se rebranche après AP/TRIM DISC | ne pas prendre le réglage du kit : exemple en 2.13 | [K] |\n"
    "| Les compensateurs électriques ne bougent pas | créer les procédures `Elevator_Trim`, `Rudder_Trim`, `Aileron_Trim` | [K] |\n"
    "| Un rhéostat n'allume rien | `HAS_AUTHORITY_OVER_SWITCH_STATE` = `True` | [K] |\n")
# ---------- 7.2
apres("| Jeux de positions | documentation : `ASOBO_ON_NORMAL_Settings` | kit : absent | écrire les nôtres |\n",
    "| Poussoir à plusieurs états | documentation : `GET_MOMENTARY_SETTINGS` | code : c'est `GET_SETTINGS` qui fait passer d'un état au suivant | `GET_SETTINGS` |\n"
    "| Plafond de triangles | page du poste : par taille d'avion, 150 000 à 500 000 pour l'intérieur | page générale : plus de classes, 1 500 000 pour l'avion entier | respecter les deux |\n"
    "| `always_execute_associate_js` | page des instruments fournis : à 1 | page des paramètres retirés : sans emploi | l'écrire, sans compter dessus |\n")
# ---------- 7.3
rem("9. Mémoire graphique réelle de l'avion actuel : jamais mesurée.", "9. **Poids réel de l'avion actuel dans le simulateur : jamais mesuré** (triangles, matériaux, mémoire). À faire en premier : la somme des niveaux 0 dépasse déjà le plafond officiel (1.7).")
rem("11. Rien n'a été essayé dans le simulateur : ni le poste, ni l'avion en général.",
    "11. Les compensateurs électriques partent-ils, malgré l'écriture différente des noms de procédure (2.9) ?\n"
    "12. Les deux interrupteurs de la balise de détresse se suivent-ils (2.9) ?\n"
    "13. Une commande à deux positions peut-elle avoir un cran (BLEED) ?\n"
    "14. ESS BUS TIE : quel schéma de lignes laisse vivre les barres essentielles quand la liaison est ouverte ? Le manuel dit ce qui reste alimenté [D PIM p. 799 et 807], pas comment le bâtir dans `systems.cfg`.\n"
    "15. Les écrans tournent-ils encore quand leur pièce est cachée (1.3) ?\n"
    "16. Rien n'a été essayé dans le simulateur : ni le poste, ni l'avion en général.")
# ---------- 8
rem("il ne laisse aucune marge. Si le poste paraît trop pauvre de près, l'alternative est d'alléger d'abord l'extérieur (moteur 561 573, fuselage 601 354 triangles).",
    "il ne laisse aucune marge. Avec l'extérieur actuel, l'avion entier ferait " + nb(total) + " triangles, pour un plafond officiel de 1 500 000 (1.7). **Alléger d'abord l'extérieur** (moteur 561 573, fuselage 601 354 triangles).")
rem("Matériaux : 10 à 12 pour tout l'intérieur, plus un par écran (6).", "Matériaux : 10 à 12 pour tout l'intérieur, plus un par écran (6). Avec les 53 de l'extérieur, cela dépasse les 65 permis : en partager. [E]")
rem("`TBM_OFF_ON_Settings`, `TBM_OFF_AUTO_ON_Settings`, `TBM_STBY_DEPLOY_Settings`… |", "les %d de 2.15 ; effets à nous : `TBM_Trim_Volant_Settings_Config`, `TBM_Pompe_AuxBP_Settings_Config`… |" % len(jx))
rem("always_execute_model_behavior=1\nalways_execute_associate_js=1\n", "always_execute_model_behavior=1\n; ligne officiellement retirée en 2024, gardée par prudence (1.3)\nalways_execute_associate_js=1\n")
rem("| 1 | Une pièce intérieure vide de décor :", "| 0 | L'avion actuel dans l'analyseur (« SimObject Statistics Profiler ») et « Debug LODs », « Force User LOD 0 » décoché | poids réel ; place qui reste pour le poste |\n| 1 | Une pièce intérieure vide de décor :")
rem("un interrupteur, un rhéostat, un écran PFD |", "un interrupteur, un rhéostat, un compensateur électrique, BLEED avec cran, un écran PFD |")
# ---------- 9
apres("| notes | notes de version du kit | `introduction/sdk-release-notes` |\n", "| obsoletes | paramètres retirés en 2024 | `content-configuration/cfg-files/cfg-files-obsolete-parameters` |\n")
apres("| prevol | visite avant vol | `content-configuration/careers/general-career-information/preflight` |\n", "| principes | avion entier : plafonds par niveau | `models-and-textures/modeling/aircraft/aircraft-modeling-general-principles` |\n")

# ---------- contrôles
for x in j["commandes"]:
    if x["niveau"] != "decor": assert txt.count(ligne(x)) == 1, ligne(x)
for mot in ("TBM_STBY_DEPLOY", "TBM_OFF_AUTO_ON", "TURBINE IGNITION SWITCH"): assert mot not in txt, mot
xml_ = re.search(r"```xml\n(.*?)```", txt[txt.index("### 2.13"):], re.S).group(1)
xml.dom.minidom.parseString("<r>" + xml_ + "</r>")
cles = set(re.findall(r"\[D:([a-zA-Z0-9.\-]+)", txt)) - {"nom"}; sec9 = txt[txt.index("### 9.1"):]
assert not [c for c in cles if "\n| %s |" % c not in sec9], [c for c in cles if "\n| %s |" % c not in sec9]
defs = set(re.findall(r'ParametersFn Name="(TBM_[A-Za-z_]+)"', xml_)); noms_ = set(re.findall(r"TBM_[A-Za-z0-9_]+_Settings(?:_Config)?", txt))
connus = {x["nom"] for x in jx} | {e["nom"] for e in j["effets_a_ecrire"]}
print("noms TBM_ inconnus :", sorted(noms_ - connus), "| définis en exemple :", sorted(defs))
assert noms_ <= connus and defs <= connus
if "--essai" not in sys.argv:
    open(F + "faits_msfs_technique.md", "w", encoding="utf-8", newline="").write(txt)
    s = json.dumps(j, ensure_ascii=False, indent=1); json.loads(s)
    open(F + "faits_msfs_technique.json", "w", encoding="utf-8", newline="").write(s)
print("écrit" if "--essai" not in sys.argv else "essai", "| md", len(txt), "caractères,", txt.count("\n"), "lignes | jeux", len(jx), "| niveaux", j["compte_par_niveau"])
