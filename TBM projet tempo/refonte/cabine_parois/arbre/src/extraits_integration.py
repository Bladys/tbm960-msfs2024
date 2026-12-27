# -*- coding: utf-8 -*-
"""Dossier integration du projet : les extraits de configuration pour qui veut monter les modeles sur un autre avion. verifier_integration.py les relit.
Ils manquaient dans la copie de travail. Ce programme les copie depuis la version stable (lue seulement) quand ils n'y sont pas, puis les accorde au paquet de la refonte :
la tablette, l'empennage, les portes et la cabine, detaches du fuselage. Sans effet au second passage.
    python extraits_integration.py <dossier du projet> [dossier integration de reference]"""
import os, re, shutil, sys
P = os.path.abspath(sys.argv[1]); I = os.path.join(P, "integration"); ICI = os.path.dirname(os.path.abspath(__file__))
REF = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.normpath(os.path.join(ICI, "..", "..", "..", "avion", "projet", "integration"))
PRE = os.path.join(P, "paquet", "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez", "presets", "Rays", "TBM960_Nez", "config", "attached_objects.cfg")
lit = lambda p: open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n"); n = 0
os.makedirs(I, exist_ok=True)
for f in sorted(os.listdir(REF)):
    if not os.path.exists(os.path.join(I, f)): shutil.copy2(os.path.join(REF, f), os.path.join(I, f)); n += 1; print("copie", f)


def ecrit(f, u):
    """garde les fins de ligne du fichier"""
    global n
    p = os.path.join(I, f); b = open(p, "rb").read(); w = (u.replace("\n", "\r\n") if b"\r\n" in b else u).encode("ascii")
    if w != b: open(p + ".neuf", "wb").write(w); os.replace(p + ".neuf", p); n += 1; print("accorde", f)


# ---- pieces accrochees : les sections du preset qui manquent a l'extrait, avec leurs commentaires, avant la note des livrees
t = lit(os.path.join(I, "attached_objects_avion.cfg")); s = lit(PRE); alias = lambda x: re.findall(r'(?m)^alias="(\w+)"', x); B = re.split(r"(?m)^(?=\[SIM_ATTACHMENT\.\d+\])", s); ajout = []
LIV = "; Livrees : ajouter a la section voulue"; assert t.count(LIV) == 1; num = max(int(k) for k in re.findall(r"(?m)^\[SIM_ATTACHMENT\.(\d+)\]", t)) + 1
for i, b in enumerate(B):
    a = alias(b)
    if len(a) != 1 or a[0] in alias(t) or a[0] == "TBM960_CALES_ZONES": continue                                  # les zones des cales sont deja expliquees dans l'extrait
    corps = b.rstrip("\n").split("\n"); fin = max(j for j, l in enumerate(corps) if l and not l.startswith(";")) + 1; av = B[i - 1].rstrip("\n").split("\n"); com = []
    while av and av[-1].startswith(";"): com.insert(0, av.pop())
    x = "\n".join(com + corps[:fin]); x = re.sub(r"\[SIM_ATTACHMENT\.\d+\]", "[SIM_ATTACHMENT.%d]" % num, x).replace("Airplanes/Rays_TBM960_Nez/attachments/Rays/", "Airplanes/MonTBM960/attachments/MaSociete/"); num += 1; ajout.append(x)
if ajout: t = t.replace(LIV, "\n\n".join(ajout) + "\n\n" + LIV)
A = "; Fuselage. Ses portes suivent les points interactifs PorteCabine, PortePilote, CoffreAvant, IssueSecours et PriseParc de flight_model.cfg ;\n; ses feux et ses lampes demandent les circuits de systems.cfg."
Z = "; Fuselage, avec l'empennage, les portes et la cabine, qui sont des pieces a part : les quatre vont ensemble, leurs images sont dans TBM960_Fuselage.\n; Les portes suivent les points interactifs PorteCabine, PortePilote, CoffreAvant, IssueSecours et PriseParc de flight_model.cfg ;\n; les feux et les lampes demandent les circuits de systems.cfg."
if Z not in t: assert t.count(A) == 1; t = t.replace(A, Z)
ecrit("attached_objects_avion.cfg", t)
# ---- copie des modeles : les feux et les effets sont passes du fuselage aux trois modules neufs ; il ne reste au fuselage que son fichier panel
t = lit(os.path.join(I, "creer_les_attachments.cmd"))
for a, z in (('if exist "%DST%\\TBM960_Fuselage\\config\\systems.cfg" (\n  echo Deja present, laisse tel quel : TBM960_Fuselage\\config\\systems.cfg\n', 'if exist "%DST%\\TBM960_Fuselage\\panel\\panel.cfg" (\n  echo Deja present, laisse tel quel : TBM960_Fuselage\\panel\\panel.cfg\n'),
             ('  for %%D in (config effects panel) do robocopy "%PAQ%\\%%D" "%DST%\\TBM960_Fuselage\\%%D" /NFL /NDL /NJH /NJS /NP >nul\n  echo TBM960_Fuselage : feux et immatriculation copies\n', '  robocopy "%PAQ%\\panel" "%DST%\\TBM960_Fuselage\\panel" /NFL /NDL /NJH /NJS /NP >nul\n  echo TBM960_Fuselage : immatriculation copiee\n'),
             ("rem ailes, train principal, groupe de parc et cales : dossiers entiers du paquet, avec leurs reglages et leurs effets\n", "rem empennage, portes, cabine, poste, tablette, ailes, train principal, groupe de parc et cales : dossiers entiers du paquet, avec leurs reglages et leurs effets\n"),
             ("for %%M in (Aile_Gauche Aile_Droite Train_Gauche Train_Droit Groupe_Parc Cales) do", "for %%M in (Empennage Portes Cabine Poste Tablette Aile_Gauche Aile_Droite Train_Gauche Train_Droit Groupe_Parc Cales) do")):
    if z not in t: assert t.count(a) == 1, a; t = t.replace(a, z)
ecrit("creer_les_attachments.cmd", t); print("extraits d'integration : %d fichier(s) ecrit(s)" % n)
