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
call :texture TBM960_Helice texture.CONE_POLI "*"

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

call :modele  TBM960_Train "TBM960_TRAIN*"
call :texture TBM960_Train texture "TBM960_TRAIN_*" "TBM960_SOUTE_*" "TBM960_ROUE_*"
call :texture TBM960_Train texture.BLANC_NEUTRE "TBM960_SOUTE_*" "TBM960_TRAIN_*" "texture.cfg"
if not exist "%DST%\TBM960_Train\config\" mkdir "%DST%\TBM960_Train\config"
if not exist "%DST%\TBM960_Train\effects\" mkdir "%DST%\TBM960_Train\effects"
if exist "%DST%\TBM960_Train\config\systems.cfg" (
  echo Deja present, laisse tel quel : TBM960_Train\config\systems.cfg
) else (
  copy "%SRC%\integration\train_systems.cfg" "%DST%\TBM960_Train\config\systems.cfg" >nul
  copy "%SRC%\integration\TBM960_PHARE_TRAIN.fx" "%DST%\TBM960_Train\effects\TBM960_PHARE_TRAIN.fx" >nul
  echo TBM960_Train : phare copie
)

echo Termine : %DST%
echo Reste a faire : config\attached_objects.cfg, engines.cfg, systems.cfg et flight_model.cfg de l'avion, voir les extraits du dossier integration.
exit /b 0

:modele
robocopy "%SRC%\model" "%DST%\%~1\model" "%~2.xml" "%~2.gltf" "%~2.bin" /NFL /NDL /NJH /NJS /NP >nul
echo %~1 : modele copie
exit /b 0

:texture
robocopy "%SRC%\%~2" "%DST%\%~1\%~2" %3 %4 %5 %6 /NFL /NDL /NJH /NJS /NP >nul
echo %~1 : %~2 copie
exit /b 0
