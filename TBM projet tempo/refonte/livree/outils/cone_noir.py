# -*- coding: utf-8 -*-
"""Le noir integral porte les memes CONE et HELICE que la livree CONE_NOIR, mais l'etape 2.9 de l'assemblage ne pose que CONE_NOIR. Ce script les recopie dans texture.NOIR_INTEGRAL (ecrit a cote puis remplace : aucun lien dur traverse).
cone_noir.py [sec] [cote=<dossier>]     sec : dit seulement ; cote : l'ancienne image y est d'abord mise de cote (donner <base>/remplaces de l'assemblage, que l'etape 5.1 regarde)
A lancer apres 2.9 et avant 5.1. Projet : refonte/avion/projet, ou TBM_PROJET."""
import os, shutil, sys
import avion as A
D, N = A.TEXTURES + ".CONE_NOIR", A.TEXTURES + ".NOIR_INTEGRAL"; NOMS = ["TBM960_%s_%s.png%s" % (j, q, x) for j in ("CONE", "HELICE") for q in ("ALBD", "COMP") for x in ("", ".xml")]
octets = lambda f: open(f, "rb").read() if os.path.exists(f) else None


def differents(): return [f for f in NOMS if octets(D + "/" + f) != octets(N + "/" + f)]


if __name__ == "__main__":
    sec = "sec" in sys.argv; cote = next((a[5:] for a in sys.argv if a.startswith("cote=")), None); l = differents(); manque = [f for f in NOMS if not os.path.exists(D + "/" + f)]
    if manque: sys.exit("ECHEC : absents de CONE_NOIR : %s" % manque)
    for f in l:
        print("  %s %s" % ("(essai)" if sec else "copie  ", f))
        if sec: continue
        if cote and os.path.exists(N + "/" + f) and not os.path.exists(cote + "/texture.NOIR_INTEGRAL/" + f): os.makedirs(cote + "/texture.NOIR_INTEGRAL", exist_ok=True); shutil.copyfile(N + "/" + f, cote + "/texture.NOIR_INTEGRAL/" + f)
        shutil.copyfile(D + "/" + f, N + "/" + f + ".neuf"); os.replace(N + "/" + f + ".neuf", N + "/" + f)
    print("%d fichiers %s ; CONE et HELICE du noir integral %s" % (len(l), "a copier" if sec else "copies", "pas a jour" if sec and l else "a jour"))
