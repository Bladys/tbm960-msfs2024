f="refonte/avion/src/fuselage/cuire_fus.py"; s=open(f,encoding="utf-8",newline="").read(); crlf="\r\n" in s; s=s.replace("\r\n","\n")
a='''TOUT = reunit()
'''
assert s.count(a)==1
s=s.replace(a,'''# occlusion des planches interieures : quatre fois plus d'echantillons, puis un lissage ilot par ilot (lisse_ao.py, Python de l'atelier). Le grain se voyait a l'ombre (retour copie 6). La peau (A, B, F, Q, D) ne change pas.
FINES = set("CPGST"); LISSEUR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lisse_ao.py"); VENV = "H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; _image, _sauve = CU.image, CU.sauve


def image_ao(nom, taille, genre):
    if not nom.endswith("_ao"): return _image(nom, taille, genre)
    im = bpy.data.images.new(nom, taille, taille, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = (1, 1, 1, 0); return im      # alpha : pixels vraiment cuits


def sauve_ao(im, D):
    if not im.name.endswith("_ao"): return _sauve(im, D)
    import subprocess
    n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1]; f = os.path.join(D, im.name); np.savez(f + "_brut.npz", ao=a[..., 0].astype(np.float16), plein=a[..., 3] > 0); bpy.data.images.remove(im); del a
    p = subprocess.run([VENV, "-X", "utf8", "-B", LISSEUR, f + "_brut.npz", f + ".png"], capture_output=True, text=True, encoding="utf-8", env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); print(p.stdout.rstrip(), flush=True); assert p.returncode == 0, "lissage de l'occlusion : " + p.stderr[-800:]; os.remove(f + "_brut.npz")


TOUT = reunit()
''')
a='''    if objs:
        lots = []'''
assert s.count(a)==1
s=s.replace(a,'''    CU.image, CU.sauve = (image_ao, sauve_ao) if L in FINES else (_image, _sauve); CU.CARTES["AO"] = ("ao", "lin", 640 if L in FINES else 160)
    if objs:
        lots = []''')
open(f,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s)
