@echo off
chcp 65001 >nul
title Enregistreur de vol du TBM 960
cd /d "%~dp0mesures_vol"
echo.
echo  Enregistreur de vol : il lit les instruments du jeu et n'envoie aucune commande.
echo  Laisse cette fenêtre ouverte, lance MSFS 2024 et vole. Ferme-la quand tu as fini.
echo  Chaque vol donne un fichier dans "%~dp0mesures_vol\vols".
echo.
"%~dp0mesures_vol\EnregistreurVol.exe" "%~dp0mesures_vol\vols"
echo.
pause
