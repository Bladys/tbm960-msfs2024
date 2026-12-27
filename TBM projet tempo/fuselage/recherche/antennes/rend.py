import sys, fitz
pdf = sys.argv[1]; out = sys.argv[2]; z = float(sys.argv[3]); pages = [int(p) for p in sys.argv[4:]]
d = fitz.open(pdf)
for p in pages:
    pg = d[p-1]
    pm = pg.get_pixmap(matrix=fitz.Matrix(z,z))
    f = f"{out}/pim_{p:03d}.png"
    pm.save(f)
    print(f, pm.width, pm.height)
