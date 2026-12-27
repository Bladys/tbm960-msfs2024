import pymupdf as fitz
b=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\empennage"
out=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\ailerons"
def rd(pdf,p,n,dpi=300):
    d=fitz.open(b+"\\"+pdf); pg=d[p-1]; pix=pg.get_pixmap(dpi=dpi); f=f"{out}\\{n}.png"; pix.save(f); print(f,pix.width,pix.height,len(pg.get_drawings()),len(pg.get_images()))
rd("pim980.pdf",672,"pim980_fig_7_4_3_roll")
rd("pim700ab.pdf",441,"pim700_fig_7_4_1_roll")
rd("pim700ab.pdf",442,"pim700_p442")
rd("pim700ab.pdf",443,"pim700_p443")
rd("pim850.pdf",581,"pim850_fig_7_4_1")
