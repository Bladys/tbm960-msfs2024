@echo off
rem TBM 960 : copie chaque modele avec ses propres textures dans un projet d'avion modulaire MSFS 2024
rem Exemple : creer_les_attachments.cmd "D:\MonProjet\PackageSources\SimObjects\Airplanes\MonTBM960" MaSociete
setlocal
if "%~2"=="" (
  echo Utilisation : %~nx0 "dossier de l'avion" NomDeSociete
  echo Exemple     : %~nx0 "D:\MonProjet\PackageSources\SimObjects\Airplanes\MonTBM960" MaSociete
  pause
  exit /b 1
)
if not exist "%~1\" (
  echo Dossier introuvable : %~1
  exit /b 1
)
set "SRC=%~dp0.."
set "DST=%~1\attachments\%~2"

call :modele  TBM960_Helice "TBM960_HELICE*"
call :texture TBM960_Helice texture "TBM960_HELICE_*" "TBM960_CONE_*"
call :texture TBM960_Helice texture.CONE_NOIR "*"

call :modele  TBM960_Capot "TBM960_CAPOT*"
call :texture TBM960_Capot texture "TBM960_CAPOT_*"
call :texture TBM960_Capot texture.BLANC_NEUTRE "TBM960_CAPOT_*" "texture.cfg"

call :modele  TBM960_Moteur "TBM960_MOTEUR*"
call :texture TBM960_Moteur texture "TBM960_MOTEUR_*" "TBM960_ALENTOUR_*" "TBM960_TAMIS_*" "TBM960_GAUFRE_*"
if not exist "%DST%\TBM960_Moteur\config\" mkdir "%DST%\TBM960_Moteur\config"
if exist "%DST%\TBM960_Moteur\config\attached_objects.cfg" (
  echo Deja present, laisse tel quel : TBM960_Moteur\config\attached_objects.cfg
) else (
  copy "%SRC%\integration\attached_objects_moteur.cfg" "%DST%\TBM960_Moteur\config\attached_objects.cfg" >nul
  echo TBM960_Moteur : config\attached_objects.cfg copie
)

call :modele  TBM960_Train "TBM960_TRAIN"
call :modele  TBM960_Train "TBM960_TRAIN_LOD?"
call :texture TBM960_Train texture "TBM960_TRAIN_ALBD*" "TBM960_TRAIN_COMP*" "TBM960_TRAIN_NORM*" "TBM960_SOUTE_*"
call :texture TBM960_Train texture "TBM960_ROUE_*"
call :texture TBM960_Train texture.BLANC_NEUTRE "TBM960_SOUTE_*" "texture.cfg"
if not exist "%DST%\TBM960_Train\config\" mkdir "%DST%\TBM960_Train\config"
if not exist "%DST%\TBM960_Train\effects\" mkdir "%DST%\TBM960_Train\effects"
if exist "%DST%\TBM960_Train\config\systems.cfg" (
  echo Deja present, laisse tel quel : TBM960_Train\config\systems.cfg
) else (
  copy "%SRC%\integration\train_systems.cfg" "%DST%\TBM960_Train\config\systems.cfg" >nul
  copy "%SRC%\integration\TBM960_PHARE_TRAIN.fx" "%DST%\TBM960_Train\effects\TBM960_PHARE_TRAIN.fx" >nul
  echo TBM960_Train : phare copie
)

call :modele  TBM960_Fuselage "TBM960_FUSELAGE*"
call :texture TBM960_Fuselage texture "TBM960_FUSELAGE_*" "TBM960_EMPENNAGE_*" "TBM960_OUVRANTS_*" "TBM960_CABINE_*"
call :texture TBM960_Fuselage texture "TBM960_ETIQUETTES_*" "TBM960_HUBLOTS_*"
call :texture TBM960_Fuselage texture.BLANC_NEUTRE "TBM960_FUSELAGE_*" "TBM960_EMPENNAGE_*" "TBM960_OUVRANTS_*" "TBM960_ETIQUETTES_*" "texture.cfg"
call :texture TBM960_Helice texture.NOIR_INTEGRAL "TBM960_HELICE_*" "TBM960_CONE_*" "texture.cfg"
call :texture TBM960_Capot texture.NOIR_INTEGRAL "TBM960_CAPOT_*" "texture.cfg"
call :texture TBM960_Train texture.NOIR_INTEGRAL "TBM960_SOUTE_*" "texture.cfg"
call :texture TBM960_Fuselage texture.NOIR_INTEGRAL "TBM960_FUSELAGE_*" "TBM960_EMPENNAGE_*" "TBM960_OUVRANTS_*" "TBM960_ETIQUETTES_*"
call :texture TBM960_Fuselage texture.NOIR_INTEGRAL "TBM960_HUBLOTS_*" "texture.cfg"
set "RAC=%SRC%\paquet\PackageSources\SimObjects\Airplanes\Rays_TBM960_Nez\attachments\Rays"
set "PAQ=%RAC%\TBM960_Fuselage"
if exist "%DST%\TBM960_Fuselage\panel\panel.cfg" (
  echo Deja present, laisse tel quel : TBM960_Fuselage\panel\panel.cfg
) else (
  robocopy "%PAQ%\panel" "%DST%\TBM960_Fuselage\panel" /NFL /NDL /NJH /NJS /NP >nul
  echo TBM960_Fuselage : immatriculation copiee
)

rem empennage, portes, cabine, poste, tablette, ailes, train principal, groupe de parc et cales : dossiers entiers du paquet, avec leurs reglages et leurs effets
for %%M in (Empennage Portes Cabine Poste Tablette Aile_Gauche Aile_Droite Train_Gauche Train_Droit Groupe_Parc Cales) do call :entier TBM960_%%M
for %%V in (BLANC_NEUTRE NOIR_INTEGRAL) do (
  call :texture TBM960_Aile_Gauche texture.%%V "TBM960_AILE_*" "TBM960_VOILURE_*" "TBM960_MECANISME_AILE_*" "TBM960_TRAIN_PRINCIPAL_*"
  call :texture TBM960_Aile_Gauche texture.%%V "texture.cfg"
  for %%M in (Aile_Droite Train_Gauche Train_Droit) do call :renvoi TBM960_%%M texture.%%V
)

echo Termine : %DST%
echo Reste a faire : config\attached_objects.cfg, engines.cfg, systems.cfg et flight_model.cfg de l'avion, voir les extraits du dossier integration.
exit /b 0

:entier
if exist "%DST%\%~1\model\" (
  echo Deja present, laisse tel quel : %~1
  exit /b 0
)
robocopy "%RAC%\%~1" "%DST%\%~1" /E /NFL /NDL /NJH /NJS /NP >nul
echo %~1 : copie du paquet
exit /b 0

:renvoi
if not exist "%DST%\%~1\%~2\" mkdir "%DST%\%~1\%~2"
(
  echo [fltsim]
  echo fallback.1=..\..\TBM960_Aile_Gauche\%~2
  echo fallback.2=..\..\TBM960_Aile_Gauche\texture
) > "%DST%\%~1\%~2\texture.cfg"
exit /b 0

:modele
robocopy "%SRC%\model" "%DST%\%~1\model" "%~2.xml" "%~2.gltf" "%~2.bin" /NFL /NDL /NJH /NJS /NP >nul
echo %~1 : modele copie
exit /b 0

:texture
robocopy "%SRC%\%~2" "%DST%\%~1\%~2" %3 %4 %5 %6 %7 %8 /NFL /NDL /NJH /NJS /NP >nul
echo %~1 : %~2 copie
exit /b 0
