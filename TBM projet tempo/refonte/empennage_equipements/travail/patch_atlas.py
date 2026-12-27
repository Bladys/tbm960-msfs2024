# ajout a atlas.py : deux objets de meme propriete « miroir » (gauche et droit d'une piece symetrique, memes UV de depart) partagent leurs places. Sans cette propriete, rien ne change.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outils")); from remplace import remplace
remplace(sys.argv[1], [("etir = []; part = {}; minces = 0\n", "etir = []; part = {}; minces = 0; paires = {}      # paires : places deja prises par la premiere piece d'une paire symetrique (propriete « miroir », meme nom pour les deux cotes)\n"),
                       ("/ np.maximum(AU, 1e-9)); cle = {}\n", "/ np.maximum(AU, 1e-9)); cle = paires.setdefault(o[\"miroir\"], {}) if o.get(\"miroir\") else {}\n")])
