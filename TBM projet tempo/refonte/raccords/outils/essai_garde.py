"""Essai de fiches_textures.garde sans Blender : un faux exportateur reecrit toutes les fiches, en cree une neuve, puis s'arrete sur une erreur. Dossier d'essai donne en argument."""
import sys, os, glob, shutil, hashlib
sys.dont_write_bytecode = True; R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); D = os.path.abspath(sys.argv[1]); sys.path.insert(0, R + "/avion/src"); import fiches_textures
assert os.sep + "raccords" + os.sep + "essai" + os.sep in D, D
for s in ("texture", "texture.CONE_NOIR"):
    os.makedirs(D + "/" + s, exist_ok=True)
    for f in glob.glob(R + "/raccords/essai/projet/" + s + "/*.png.xml"): shutil.copy2(f, D + "/" + s)
md = lambda: {os.path.relpath(f, D): hashlib.md5(open(f, "rb").read()).hexdigest() for f in glob.glob(D + "/texture*/*.png.xml")}; a = md(); print(len(a), "fiches")
for erreur in (False, True):
    try:
        with fiches_textures.garde(D):
            for f in glob.glob(D + "/texture*/*.png.xml"): open(f, "w").write("<BitmapConfiguration/>")
            assert md() != a; open(D + "/texture/NEUVE%d.png.xml" % erreur, "w").write("neuve")
            if erreur: raise RuntimeError("export interrompu")
    except RuntimeError as e: print("erreur transmise :", e)
    b = md(); print("identiques :", all(b[k] == v for k, v in a.items()), "; fiche neuve laissee :", os.path.relpath(D + "/texture/NEUVE%d.png.xml" % erreur, D) in b or os.path.exists(D + "/texture/NEUVE%d.png.xml" % erreur)); a = b
