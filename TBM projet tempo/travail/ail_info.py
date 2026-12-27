import fitz, sys
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\ailerons"
d=fitz.open(pdf)
print(len(d))
for p in (610,611,612,613,614,615,692,694,696,698,700,714,716):
    pg=d[p-1]
    print(p, pg.rect, len(pg.get_images()), len(pg.get_drawings()))
