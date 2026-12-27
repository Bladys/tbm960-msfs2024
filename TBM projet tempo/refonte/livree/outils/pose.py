# -*- coding: utf-8 -*-
"""Range la livree finie de sortie/ dans la copie de travail (remplace essai_2312/livree_060.py, qui recopiait PAR-DESSUS les fichiers).
Les images de refonte/avion/projet sont des liens durs partages avec le paquet de travail et les essais des autres zones : ecrire dedans changerait tous ces dossiers. Ici chaque fichier est ecrit a cote, puis mis a la place de l'ancien : le lien est rompu, les autres gardent leur version.
pose.py [sec]     sec : dit ce qui serait fait, sans rien ecrire
 1. projet/texture.RAYSTUDIO_N530VX : les images et leurs fiches ; les deux apercus d'immatriculation transparents (visionneur seulement)
 2. paquet/.../liveries/Rays/Raystudio_N530VX : livery.cfg, texture/texture.cfg, thumbnail ; les images y sont mises par paquet.py
Refuse de poser une livree plus ancienne que le Noir integral dont elle part, d'une autre liste de fichiers, ou qui garde des alertes de livree.py (RS_ALERTES_VUES=1 : posee quand meme, une fois les alertes lues)."""
import os, sys
from PIL import Image
import avion as A
Image.MAX_IMAGE_PIXELS = None
SRC, SEC = A.SORTIE, "sec" in sys.argv[1:]; T, N = A.TEXTURES + ".RAYSTUDIO_N530VX", A.TEXTURES + ".NOIR_INTEGRAL"; D, M = A.LIVREES + "/Raystudio_N530VX", A.LIVREES + "/Noir_Integral"; STABLE = os.path.join(os.path.dirname(A.T), "avion")
octets = lambda f: open(f, "rb").read()
n = 0


def met(b, o):
    global n
    if os.path.exists(b) and octets(b) == o: return
    n += 1; print("  %s %s%s" % ("(essai)" if SEC else "pose   ", os.path.relpath(b, A.PROJET), "" if not os.path.exists(b) or os.stat(b).st_nlink < 2 else "   (lien dur rompu, %d dossiers gardent l'ancienne)" % (os.stat(b).st_nlink - 1)))
    if SEC: return
    os.makedirs(os.path.dirname(b), exist_ok=True); c = b + ".tmp_livree"
    with open(c, "wb") as f: f.write(o)
    os.replace(c, b)


def main():
    assert not os.path.normcase(os.path.abspath(A.PROJET)).startswith(os.path.normcase(os.path.abspath(STABLE)) + os.sep), "la version stable ne se touche pas"
    al = A.alertes()
    if al is None: sys.exit("ECHEC  %s absent : livree.py n'est pas alle au bout ici" % A.ALERTES)
    if al: print("\n".join("%s  %s" % ("A VOIR" if os.environ.get("RS_ALERTES_VUES") else "ECHEC", x) for x in al))
    if al and not os.environ.get("RS_ALERTES_VUES"): sys.exit("ECHEC  %d alerte(s) de livree.py ci-dessus, rien n'est pose : corriger, ou relancer avec RS_ALERTES_VUES=1" % len(al))
    images = sorted(f for f in os.listdir(SRC + "/texture") if f.endswith((".png", ".png.xml"))); modele = sorted(f for f in os.listdir(N) if f.endswith((".png", ".png.xml")) and "APERCU" not in f); assert images == modele, ("liste differente de Noir integral", sorted(set(images) ^ set(modele)))
    vieux = [f for f in images if os.path.getmtime(N + "/" + f) > os.path.getmtime(SRC + "/texture/" + f)]; assert not vieux, ("Noir integral refait apres la livree : relancer livree.py", vieux)
    for f in images:
        if f.endswith(".png"): a, b = Image.open(SRC + "/texture/" + f), Image.open(N + "/" + f); assert (a.size, a.mode) == (b.size, b.mode), (f, a.size, a.mode, b.size, b.mode)
    for f in images: met(T + "/" + f, octets(SRC + "/texture/" + f))
    for f in ("TBM960_IMMATRICULATION_APERCU_ALBD.png", "TBM960_IMMATRICULATION_DERIVE_APERCU_ALBD.png"):
        if os.path.exists(N + "/" + f): import io; o = io.BytesIO(); Image.new("RGBA", Image.open(N + "/" + f).size, (235, 235, 235, 0)).save(o, "PNG"); met(T + "/" + f, o.getvalue())
    trop = sorted(f for f in os.listdir(T) if f.endswith((".png", ".png.xml")) and f not in images and "APERCU" not in f)
    if trop: print("  a voir : images de l'ancienne livree sans equivalent dans Noir integral, laissees en place :", trop)
    for f in ("livery.cfg", "texture/texture.cfg"): met(D + "/" + f, octets(SRC + "/" + f))
    assert octets(SRC + "/texture/texture.cfg") == octets(M + "/texture/texture.cfg"); v = sorted(os.listdir(SRC + "/thumbnail")); assert v == sorted(os.listdir(M + "/thumbnail")), v
    for f in v: met(D + "/thumbnail/" + f, octets(SRC + "/thumbnail/" + f))
    print("%d fichiers %s ; %d images et fiches verifiees" % (n, "a poser" if SEC else "poses", len(images)))


if __name__ == "__main__": main()
