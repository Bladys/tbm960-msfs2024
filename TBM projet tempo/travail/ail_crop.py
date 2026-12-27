import pymupdf as fitz
pdf=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\refs\pim960\pim960.pdf"
out=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\ailerons"
d=fitz.open(pdf)
# coordinates in pdf points; images above were 1335 px wide for 397 pt => 3.3627 px/pt
s=397/1335
crops={
 "fig742_C_spoiler_control":(696,(170,1020,920,1450)),
 "fig742_D_aileron_control":(696,(320,1340,1050,1800)),
 "fig742_B_fuselage_roll_lever":(696,(760,770,1160,1180)),
 "fig742_A_wheels":(696,(170,310,930,1015)),
 "fig741_wing":(694,(700,960,1200,1460)),
 "fig743_wing":(698,(960,1080,1200,1360)),
 "fig744_B_actuator":(700,(150,1080,1200,1760)),
}
for n,(p,(x0,y0,x1,y1)) in crops.items():
    r=fitz.Rect(x0*s,y0*s,x1*s,y1*s)
    w=(x1-x0)*s
    dpi=int(1800/w*72)
    pix=d[p-1].get_pixmap(dpi=min(dpi,1400),clip=r)
    f=f"{out}\\{n}.png"; pix.save(f); print(f,pix.width,pix.height,dpi)
