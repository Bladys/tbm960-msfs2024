import pymupdf as fitz
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\ailerons"
d=fitz.open(pdf)
names={694:"fig_7_4_1_roll_1",696:"fig_7_4_2_roll_2",698:"fig_7_4_3_rolltrim_1",700:"fig_7_4_4_rolltrim_2",714:"fig_7_4_9_rudder_1",716:"fig_7_4_10_rudder_2",614:"fig_7_2_4_flaps_1",616:"fig_7_2_5_flaps_2",610:"p610",611:"p611"}
for p,n in names.items():
    pix=d[p-1].get_pixmap(dpi=300)
    f=f"{out}\\{n}.png"
    pix.save(f); print(f,pix.width,pix.height)
