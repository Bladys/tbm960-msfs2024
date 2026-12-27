import sys, os, zipfile
z = zipfile.ZipFile(sys.argv[1]); d = os.path.abspath(sys.argv[2]); assert not os.path.exists(d) or not os.listdir(d), "dossier pas vide"
os.makedirs(d, exist_ok=True)
for i in z.infolist():
    q = os.path.abspath(os.path.join(d, i.filename)); assert q.startswith(d + os.sep), i.filename; assert (i.external_attr >> 16) & 0o170000 != 0o120000, "lien"
    z.extract(i, d)
print(sum(len(f) for _, _, f in os.walk(d)), "fichiers dans", d)
