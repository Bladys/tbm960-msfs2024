import pymupdf as fitz, shutil
src=r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\tool-results\webfetch-1798012492205-886nrb.pdf"
out=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\ailerons"
d=fitz.open(src); print(len(d))
for i,p in enumerate(d):
    t=p.get_text()
    if "Control Surface Deflections" in t or "Spoiler" in t: print("page",i+1)
pg=d[17]; pix=pg.get_pixmap(dpi=170); pix.save(out+r"\tcds_easa_a010_i22_p18_debattements.png"); print(pix.width,pix.height)
for w in ("aileron","Aileron","spoiler","winglet","Winglet","wing","0322"):
    for i,p in enumerate(d):
        for l in p.get_text().splitlines():
            if w in l: print(i+1,w,"|",l.strip()[:160])
