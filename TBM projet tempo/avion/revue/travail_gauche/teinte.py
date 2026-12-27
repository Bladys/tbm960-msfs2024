from PIL import Image
import numpy as np
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/"
def m(f,pts,r=4):
    im=np.asarray(Image.open(f).convert("RGB")).astype(float)
    for n,x,y in pts:
        b=im[y-r:y+r+1,x-r:x+r+1].reshape(-1,3).mean(0); print("  %-34s %s  B-R %.0f"%(n,b.round().astype(int),b[2]-b[0]))
print("651"); m(D+"travail_gauche/ph_karman651.jpg",[("fuselage noir au dessus karman",600,370),("fuselage noir",500,380),("fuselage noir mil",900,290),("karman bride haut",560,410),("karman bride",640,405),("karman nez",470,450),("filet noir bande",800,265)])
print("22"); m(D+"travail_gauche/ph_karman22.jpg",[("fuselage noir",900,250),("fuselage noir 2",700,280),("fuselage noir av",1300,350),("karman bride",800,335),("karman bride 2",1000,340),("karman bride 3",1200,380),("karman nez",1270,420)])
print("modele a16"); m(D+"images/a16_carenage_aile.png",[("fuselage noir au dessus karman",700,400),("fuselage noir",900,350),("karman bride",900,470),("karman bride 2",700,470),("karman porte",1100,470),("nez karman",300,540)])
print("modele hf_cabine"); m(D+"photos/p_hf_cabine.png",[("fuselage",60,800),("karman",60,930)])
