# -*- coding: utf-8 -*-
"""Images de sortie : rendus de la zone et comparaisons avant (24/12) et apres (25/12). avant_apres.py -> sortie/images/"""
import os, shutil, sys
from PIL import Image, ImageDraw, ImageFont
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; I = Z + "travail/images/"; S = Z + "sortie/images/"; os.makedirs(S, exist_ok=True)
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26)
def paire(nom, titre, v, a=None):
    x, y = Image.open(I + "avant/" + (a or v)).convert("RGB"), Image.open(I + v).convert("RGB"); w, h = 960, 540; W = Image.new("RGB", (2 * w + 6, h + 44), (24, 24, 26)); W.paste(x.resize((w, h), Image.LANCZOS), (0, 44)); W.paste(y.resize((w, h), Image.LANCZOS), (w + 6, 44)); d = ImageDraw.Draw(W); d.text((14, 4), titre + " : 24 décembre", font=F, fill=(210, 210, 210)); d.text((w + 20, 4), "25 décembre", font=F, fill=(210, 210, 210)); W.save(S + nom, quality=93); print(nom, W.size)
for f, c in (("txt_volant.png", "volant.png"), ("txt_ext.png", "corne_exterieure.png"), ("txt_cuir.png", "cuir.png"), ("txt_ph.png", "volant_vu_comme_la_photo_01b.png"), ("txt_ped.png", "palonniers.png"), ("txt_pedale.png", "pedale.png"), ("txt_appui_ped.png", "palonniers_freins_enfonces.png"), ("txt_pil.png", "volant_vu_du_pilote.png")):
    if os.path.exists(I + f) and os.path.getmtime(I + f) > os.path.getmtime(I + "avant/" + "txt_volant.png"): shutil.copy2(I + f, S + c); print("copie", c)
for n, t, v in (("avant_apres_cuir.jpg", "Cuir et couture", "txt_cuir.png"), ("avant_apres_corne.jpg", "Corne extérieure", "txt_ext.png"), ("avant_apres_pedales.jpg", "Palonniers", "txt_ped.png"), ("avant_apres_volant.jpg", "Volant", "txt_volant.png")): paire(n, t, v)
