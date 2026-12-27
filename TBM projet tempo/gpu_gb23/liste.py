import sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); L = z.infolist(); print(len(L), "entrees,", round(sum(i.file_size for i in L) / 1e6, 1), "Mo decompresses")
mal = [i.filename for i in L if i.filename.startswith(("/", "\\")) or ".." in i.filename.replace("\\", "/").split("/") or ":" in i.filename]; print("chemins dangereux :", mal)
for i in L: print("%12d  %s" % (i.file_size, i.filename))
