# livraison de l'avion complet dans le projet. usage : livrer_avion.sh <etapes>
#   s sauvegarde de ce qui est deja livre, p fichiers du projet, i integration, r sources, m mode d'emploi, v visionneur, g images, k paquet (sources et, s'il est la, resultat du compilateur)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"; set -e; A="$SP/avion"; J="$A/projet"; D="$P"; E=$1; S="/h/TBM 980/TBM 960/TBM projet tempo/${SAUVEGARDE:-sauvegarde_0912_sans_ailes}"
sauve() { [ -d "$S" ] || { echo "PAS DE SAUVEGARDE : etape s d'abord"; exit 1; }; }
case $E in *s*) [ -e "$S" ] && echo "sauvegarde deja faite" || { mkdir -p "$S/paquet"; for f in "$D"/*.blend "$D"/*.html "$D"/*.md; do cp -p "$f" "$S/"; done; for d in model texture texture.BLANC_NEUTRE texture.CONE_NOIR texture.NOIR_INTEGRAL rendus source integration; do cp -rp "$D/$d" "$S/"; done
  cp -rp "$D/paquet/PackageSources" "$D/paquet/PackageDefinitions" "$D/paquet/TBM960_NEZ.xml" "$D/paquet/compiler.ps1" "$S/paquet/"; du -sh "$S" | cut -f1; }; echo SAUVEGARDE ok;; esac
# remplace un dossier livre par un dossier prepare : copie, puis retire du dossier livre ce qui n'existe plus (chaque fichier retire est dans la sauvegarde)
pareil() { local a="$1" b="$2" n="$3"; sauve; mkdir -p "$b"; (cd "$a" && find . -type f) | sort > "$A/journaux/liste_neuve.txt"; cp -rp "$a/." "$b/"; (cd "$b" && find . -type f) | sort > "$A/journaux/liste_livree.txt"
  comm -13 "$A/journaux/liste_neuve.txt" "$A/journaux/liste_livree.txt" | while IFS= read -r f; do if [ -e "$S/$n/$f" ]; then rm -- "$b/$f"; echo "retire $n/${f#./}"; else echo "INCONNU, laisse : $n/${f#./}"; fi; done; }
case $E in *p*) sauve; for f in "$J"/TBM960_*.blend; do cp -p "$f" "$D/"; done; for d in model texture texture.BLANC_NEUTRE; do pareil "$J/$d" "$D/$d" "$d"; done; for d in texture.CONE_NOIR texture.NOIR_INTEGRAL texture.RAYSTUDIO_N530VX; do mkdir -p "$D/$d"; cp -p "$J/$d"/* "$D/$d/"; done
  if [ -d "$D/texture.CONE_POLI" ]; then for f in "$D/texture.CONE_POLI"/*; do [ -e "$S/texture.CONE_POLI/$(basename "$f")" ] && rm -- "$f"; done; rmdir "$D/texture.CONE_POLI" && echo "retire texture.CONE_POLI (le cone poli est maintenant dans texture)"; fi; echo PROJET ok;; esac
case $E in *i*) pareil "$J/integration" "$D/integration" integration; echo INTEGRATION ok;; esac
case $E in *r*) "$PY" -X utf8 "$W/avion/prepare_sources.py" "$W/avion/src" "$W/avion/source_livree" "$W/atelier" ${FAMILLES:-gpu cales}; pareil "$A/source_livree" "$D/source" source; echo SOURCES ok;; esac
case $E in *m*) sauve; [ -s "$A/LISEZMOI.md" ] && ! grep -q "{{" "$A/LISEZMOI.md" && cp "$A/LISEZMOI.md" "$D/LISEZMOI.md"; [ -s "$A/A_VERIFIER_DANS_MSFS.md" ] && cp "$A/A_VERIFIER_DANS_MSFS.md" "$D/"; echo MODE_EMPLOI ok;; esac
case $E in *v*) sauve; cp -p "$J/VISIONNEUR_TBM960.html" "$D/"; [ -e "$S/VISIONNEUR_TBM960_HELICE.html" ] && [ -e "$D/VISIONNEUR_TBM960_HELICE.html" ] && rm -- "$D/VISIONNEUR_TBM960_HELICE.html" && echo "ancien visionneur remplace"; echo VISIONNEUR ok;; esac
case $E in *g*) pareil "$A/images_livrees" "$D/rendus" rendus; ls "$D/rendus" | wc -l; echo IMAGES ok;; esac
case $E in *k*) sauve; for d in PackageDefinitions PackageSources; do pareil "$J/paquet/$d" "$D/paquet/$d" "paquet/$d"; done; cp -p "$J/paquet/TBM960_NEZ.xml" "$J/paquet/compiler.ps1" "$D/paquet/"; echo PAQUET ok;; esac
cd "$P"
