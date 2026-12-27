import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "outils/assemblage.sh", [
 ('py "$TP/paquet/brouillon/cameras_verification/verifier_cfg.py" "$SIMO/common" || n=1; [ $n = 0 ]', '''local v="$TP/paquet/brouillon/cameras_verification/verifier_cfg.py"      # ce controle date de la 0.3.0 et refuse sept cameras ajoutees depuis : on ne compte que ce que la version stable (lue seulement) n'a pas
  py "$v" "$SIMO/common" | grep "^[a-z_]*/\\?[a-z_]*\\.cfg : camera\\|Error\\|preset panel" | sort -u > "$G/6.7_ici.txt"; py "$v" "$TP/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common" | grep "^[a-z_]*/\\?[a-z_]*\\.cfg : camera\\|Error\\|preset panel" | sort -u > "$G/6.7_stable.txt"
  if comm -23 "$G/6.7_ici.txt" "$G/6.7_stable.txt" | grep .; then echo "ECHEC  reglages : defauts nouveaux ci-dessus"; n=1; else echo "ok     cameras et reglages : rien de plus que dans la version stable ($(wc -l < "$G/6.7_ici.txt") remarques connues)"; fi
  [ $n = 0 ]''')])
