# -*- coding: utf-8 -*-
"""empreintes.py : les cartes posees dans la copie sont-elles bien les dernieres livrees par les zones ? Compare chaque zones/<zone>/sortie/texture/CKP_*.png a l'image du module TBM960_Cockpit (et du paquet d'essai).
Meme taille : memes octets (SHA-256). Image reduite par integre.py (TAILLE_MAX) : la reduction doit etre celle des octets livres, refaite ici. Ecrit journaux/empreintes.txt.
python outils/empreintes.py   ->  code 0 si tout est a jour"""
import glob, hashlib, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lieux
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
heure = lambda p: time.strftime("%d/%m %H:%M:%S", time.localtime(os.path.getmtime(p)))


def compare():
    """(nombre de cartes, defauts, lignes)"""
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; pb = []; n = 0; L = ["Cartes livrees et cartes posees, " + time.strftime("%d/%m/%Y %H:%M:%S")]; ici = lieux.DST + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Cockpit/texture/"
    essai = lieux.ESSAI + "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/attachments/Rays/TBM960_Cockpit/texture/"
    for a in sorted(glob.glob(lieux.D + "/zones/*/sortie/texture/CKP_*.png")):
        f = os.path.basename(a); n += 1; s = sha(a)
        for ou, b in (("copie", ici + f), ("essai", essai + f)):
            if ou == "essai" and not os.path.isdir(essai): continue
            if not os.path.exists(b): pb.append("%s absente (%s)" % (f, ou)); L.append("ABSENTE  %s %s" % (ou, f)); continue
            ia, ib = Image.open(a), Image.open(b)
            if ia.size == ib.size: ok = sha(b) == s; e = "identique" if ok else "DIFFERENTE"
            else: ok = np.array_equal(np.asarray(ia.convert("RGB").resize(ib.size, Image.BOX)), np.asarray(ib.convert("RGB"))); e = "reduite %d -> %d, %s" % (ia.size[0], ib.size[0], "bonne source" if ok else "MAUVAISE SOURCE")
            if not ok and f.endswith("_COMP.png"):                 # l'export du socle fonce le canal rouge (ombre portee par les autres zones) : vert (rugosite) et bleu (metal) doivent rester ceux de la zone
                x, y = np.asarray(ia.convert("RGB").resize(ib.size, Image.BOX)).astype(int), np.asarray(ib.convert("RGB")).astype(int); ok = np.abs(x[..., 1:] - y[..., 1:]).max() <= 1 and (y[..., 0] - x[..., 0]).max() <= 2; e = "%s, rugosite et metal identiques, ombre d'ensemble ajoutee" % ("meme taille" if ia.size == ib.size else "reduite %d -> %d" % (ia.size[0], ib.size[0])) if ok else e
            if not ok: pb.append("%s (%s) : %s" % (f, ou, e))
            L.append("%-5s %-28s livree %s  sha256 %s  %s" % (ou, f, heure(a), s[:16], e))
    os.makedirs(lieux.JOURNAUX, exist_ok=True); p = lieux.JOURNAUX + "/empreintes.txt"; open(p + ".neuf", "w", encoding="utf-8").write("\n".join(L + ["%d cartes, %d defaut(s)" % (n, len(pb))]) + "\n"); os.replace(p + ".neuf", p); return n, pb, L


if __name__ == "__main__": n, pb, L = compare(); print("\n".join(L)); print("%d cartes, %d defaut(s)" % (n, len(pb))); sys.exit(1 if pb else 0)
