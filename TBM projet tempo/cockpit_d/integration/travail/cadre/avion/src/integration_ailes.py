# -*- coding: utf-8 -*-
"""Ajoute les ailes, le train principal, le groupe de parc et les cales aux extraits du dossier integration (pour monter les modeles sur un autre avion).
python integration_ailes.py <projet>      une seule fois, apres ailes_paquet.py"""
import os, sys
D = os.path.join(sys.argv[1], "integration"); ECRIT = {}


def lit(n):
    if n not in ECRIT: b = open(os.path.join(D, n), encoding="ascii", newline="").read(); ECRIT[n] = [b.replace("\r\n", "\n"), "\r\n" if "\r\n" in b else "\n"]
    return ECRIT[n][0]


def remplace(n, a, b):
    s = lit(n); assert s.count(a) == 1, (n, s.count(a), a[:90]); ECRIT[n][0] = s.replace(a, b)


# ------------------------------------------------------------------ objets attaches
A = "attached_objects_avion.cfg"; t = """; Ailes et train principal. Les quatre modeles vont ensemble : les trois derniers prennent leurs images dans le dossier texture du premier (fichier texture.cfg).
; Les volets, les ailerons, le compensateur et le train suivent les variables du simulateur ; il faut donc dans flight_model.cfg des volets a 34 degres, des ailerons a 15 degres vers le haut et 20 vers le bas,
; et les points de contact RoueGauche (n 1) et RoueDroite (n 2) du paquet : 5.20 in d'ecrasement avion pose, 6.50 in en butee. Leurs feux demandent les circuits de systems.cfg du paquet.
"""
for k, (dossier, modele) in enumerate((("Aile_Gauche", "AILE_GAUCHE"), ("Aile_Droite", "AILE_DROITE"), ("Train_Gauche", "TRAIN_GAUCHE"), ("Train_Droit", "TRAIN_DROIT")), 6):
    t += '[SIM_ATTACHMENT.%d]\nattachment_root="SimObjects/Airplanes/MonTBM960/attachments/MaSociete/TBM960_%s/"\nattachment_file="model/TBM960_%s.xml"\nattach_to_model="exterior"\nattach_to_model_minsize=0\nattach_offset=0,0,-1.10\nalias="TBM960_%s"\n\n' % (k, dossier, modele, modele)
remplace(A, "; Cales de la roue avant : elles sont attachees au train, pas a l'avion,", t + "; Cales de la roue avant : elles sont attachees au train, pas a l'avion,")
remplace(A, "; Elles suivent l'etat officiel des cales du simulateur, (A:COVER ON:0, Bool).\n", """; Cales des roues principales : meme section dans TBM960_Train_Gauche\\config\\attached_objects.cfg avec TBM960_CALES_GAUCHE, le noeud COULISSE_G et attach_offset=0,-0.1905,0 ;
; dans TBM960_Train_Droit, TBM960_CALES_DROITE et le noeud COULISSE_D. creer_les_attachments.cmd copie ces fichiers ; il reste a y remplacer Rays_TBM960_Nez et Rays par vos noms.
; Zones de clic : un clic peut se perdre sur une piece attachee a une autre. Attacher aussi directement a l'avion, avec attach_offset=0,0,-1.10 et always_execute_model_behavior=1,
; le modele invisible TBM960_Cales\\model\\TBM960_CALES_ZONES.xml : il double les zones des trois paires.
; Elles suivent l'etat officiel des cales du simulateur, (A:COVER ON:0, Bool).
""")
for a in ("(sections du capot, du train et du fuselage)", "(sections du capot, du train, de l'helice et du fuselage)"): remplace(A, a, a.replace("du fuselage)", "du fuselage, des ailes et du train principal)").replace("du train et", "du train avant,").replace("du train, de l'helice et", "du train avant, de l'helice,"))

# ------------------------------------------------------------------ copie des fichiers
C = "creer_les_attachments.cmd"
remplace(C, 'call :modele  TBM960_Train "TBM960_TRAIN*"\ncall :texture TBM960_Train texture "TBM960_TRAIN_*" "TBM960_SOUTE_*" "TBM960_ROUE_*"\ncall :texture TBM960_Train texture.BLANC_NEUTRE "TBM960_SOUTE_*" "TBM960_TRAIN_*" "texture.cfg"\n',
         'call :modele  TBM960_Train "TBM960_TRAIN"\ncall :modele  TBM960_Train "TBM960_TRAIN_LOD?"\ncall :texture TBM960_Train texture "TBM960_TRAIN_ALBD*" "TBM960_TRAIN_COMP*" "TBM960_TRAIN_NORM*" "TBM960_SOUTE_*"\ncall :texture TBM960_Train texture "TBM960_ROUE_*"\ncall :texture TBM960_Train texture.BLANC_NEUTRE "TBM960_SOUTE_*" "texture.cfg"\n')
remplace(C, 'for %%M in (Helice Capot Train Fuselage) do call :texture TBM960_%%M texture.NOIR_INTEGRAL "*"\nset "PAQ=%SRC%\\paquet\\PackageSources\\SimObjects\\Airplanes\\Rays_TBM960_Nez\\attachments\\Rays\\TBM960_Fuselage"\n',
         'call :texture TBM960_Helice texture.NOIR_INTEGRAL "TBM960_HELICE_*" "TBM960_CONE_*" "texture.cfg"\ncall :texture TBM960_Capot texture.NOIR_INTEGRAL "TBM960_CAPOT_*" "texture.cfg"\ncall :texture TBM960_Train texture.NOIR_INTEGRAL "TBM960_SOUTE_*" "texture.cfg"\n'
         'call :texture TBM960_Fuselage texture.NOIR_INTEGRAL "TBM960_FUSELAGE_*" "TBM960_EMPENNAGE_*" "TBM960_OUVRANTS_*" "TBM960_ETIQUETTES_*"\ncall :texture TBM960_Fuselage texture.NOIR_INTEGRAL "TBM960_HUBLOTS_*" "texture.cfg"\n'
         'set "RAC=%SRC%\\paquet\\PackageSources\\SimObjects\\Airplanes\\Rays_TBM960_Nez\\attachments\\Rays"\nset "PAQ=%RAC%\\TBM960_Fuselage"\n')
remplace(C, "echo Termine : %DST%\n", """rem ailes, train principal, groupe de parc et cales : dossiers entiers du paquet, avec leurs reglages et leurs effets
for %%M in (Aile_Gauche Aile_Droite Train_Gauche Train_Droit Groupe_Parc Cales) do call :entier TBM960_%%M
for %%V in (BLANC_NEUTRE NOIR_INTEGRAL) do (
  call :texture TBM960_Aile_Gauche texture.%%V "TBM960_AILE_*" "TBM960_VOILURE_*" "TBM960_MECANISME_AILE_*" "TBM960_TRAIN_PRINCIPAL_*"
  call :texture TBM960_Aile_Gauche texture.%%V "texture.cfg"
  for %%M in (Aile_Droite Train_Gauche Train_Droit) do call :renvoi TBM960_%%M texture.%%V
)

echo Termine : %DST%
""")
remplace(C, ":modele\nrobocopy ", """:entier
if exist "%DST%\\%~1\\model\\" (
  echo Deja present, laisse tel quel : %~1
  exit /b 0
)
robocopy "%RAC%\\%~1" "%DST%\\%~1" /E /NFL /NDL /NJH /NJS /NP >nul
echo %~1 : copie du paquet
exit /b 0

:renvoi
if not exist "%DST%\\%~1\\%~2\\" mkdir "%DST%\\%~1\\%~2"
(
  echo [fltsim]
  echo fallback.1=..\\..\\TBM960_Aile_Gauche\\%~2
  echo fallback.2=..\\..\\TBM960_Aile_Gauche\\texture
) > "%DST%\\%~1\\%~2\\texture.cfg"
exit /b 0

:modele
robocopy """)
remplace(C, 'robocopy "%SRC%\\%~2" "%DST%\\%~1\\%~2" %3 %4 %5 %6 /NFL', 'robocopy "%SRC%\\%~2" "%DST%\\%~1\\%~2" %3 %4 %5 %6 %7 %8 /NFL')      # le cinquieme motif etait ignore : texture.cfg manquait dans la livree blanche du fuselage
for n, (s, fin) in ECRIT.items():
    s.encode("ascii"); p = os.path.join(D, n); open(p + ".neuf", "w", encoding="ascii", newline="").write(s.replace("\n", fin)); os.replace(p + ".neuf", p); print("ecrit", n)
