import os, sys, shutil
n = t = 0
for d, D, L in os.walk(sys.argv[1], followlinks=False):
    D[:] = [x for x in D if not os.lstat(os.path.join(d, x)).st_file_attributes & 1024]
    for f in L:
        p = os.path.join(d, f); s = os.stat(p)
        if s.st_nlink > 1: n += 1; t += s.st_size
        if s.st_nlink > 1 and "fait" in sys.argv: q = p + ".sep"; shutil.copy2(p, q); assert os.path.getsize(q) == s.st_size; os.replace(q, p)
print("fichiers partages", n, "Go %.2f" % (t / 2**30))
