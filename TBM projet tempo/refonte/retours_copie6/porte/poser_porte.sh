#!/bin/bash
# A LANCER PAR LE COORDINATEUR, jeu ferme, AVANT reunion.sh, et de nouveau apres toute livraison de la coque : les deux branchements de la zone porte en une commande. Sans effet la deuxieme fois.
# 1. reunion.sh passe par construire6.py (sinon la plaque des limites est hachee et l'etiquette de la prise mal posee)   2. la platine des prises casque du copilote est reposee sur la paroi neuve (sinon deux marques noires)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; T="H:/TBM 980/TBM 960/TBM projet tempo"; B="refonte/porte6/avant_montage/poser_porte_$(date +%d%m_%H%M%S)"; mkdir -p "$B"; C=cockpit_d/zones/coque/sortie/coque_bas.blend
cp -p refonte/porte6/reunion.sh "$C" "$B/" || exit 1
grep -q 'porte6/construire6.py' refonte/porte6/reunion.sh || sed -i 's#bl "$SF/construire_fus.py"#bl "$W/porte6/construire6.py"#' refonte/porte6/reunion.sh
grep -q 'porte6/construire6.py' refonte/porte6/reunion.sh && echo "1. reunion.sh : construire6.py branche" || { echo "ECHEC 1"; exit 1; }
LIMITE=300 bl "$T/refonte/retours_copie6/porte/pose_prise.py" "$T/$C"; echo "2. platine du copilote : voir la ligne ci-dessus"; echo "sauvegardes : $B"
