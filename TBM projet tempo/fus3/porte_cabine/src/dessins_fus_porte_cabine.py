# -*- coding: utf-8 -*-
"""Etiquettes du module porte_cabine : dessine(dossier) ecrit un PNG par entree de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
Modeles : placards 19 a 22 du manuel TBM 960 (section 2.9), redessines d'apres leurs proportions ; PUSH au bout du levier exterieur ; tailles relevees sur les photos.
Coordonnees des dessins : pouces, origine au centre de l'etiquette, x dans le sens de lecture, y vers le haut."""
import os, math

PPP, E = 300, 3                                      # finesse des images, surechantillonnage


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = PPP * E; POL = r"C:\Windows\Fonts"; noir, blanc, rouge = (20, 20, 22, 255), (243, 243, 240, 255), (205, 18, 24, 255)

    def police(nom, h):
        """police dont les capitales ont la hauteur h, en pouces."""
        f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(h * q * 1000 / (b[3] - b[1]))))
    A, B = "arial.ttf", "arialbd.ttf"; rad = math.radians

    class Toile:
        def __init__(s, l, h, fond=(0, 0, 0, 0), o=(0, 0)):
            s.l, s.h, s.o = l, h, o; s.im = Image.new("RGBA", (round(l * q), round(h * q)), fond); s.d = ImageDraw.Draw(s.im)

        def p(s, x, y): return ((x + s.o[0] + s.l / 2) * q, (s.h / 2 - y - s.o[1]) * q)

        def poly(s, L, coul): s.d.polygon([s.p(*c) for c in L], fill=coul)

        def trait(s, L, ep, coul):
            L = [s.p(*c) for c in L]; s.d.line(L, fill=coul, width=max(1, round(ep * q)), joint="curve"); r = ep * q / 2
            for x, y in L: s.d.ellipse((x - r, y - r, x + r, y + r), fill=coul)

        def secteur(s, r0, r1, a0, a1, coul=None, ep=0.0, n=90):
            """secteur d'anneau : rempli, ou en trait d'epaisseur ep pose a l'interieur du bord."""
            e = ep / 2 if ep else 0; k = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; L = [((r1 - e) * math.cos(rad(a)), (r1 - e) * math.sin(rad(a))) for a in k] + [((r0 + e) * math.cos(rad(a)), (r0 + e) * math.sin(rad(a))) for a in k[::-1]]
            s.trait(L + L[:1], ep, coul) if ep else s.poly(L, coul)

        def texte(s, x, y, t, f, coul, chasse=0.0):
            """capitales centrees en x, y au milieu de leur hauteur."""
            H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; W = [f.getlength(c) + chasse * q for c in t]; l = sum(W) - chasse * q; X, Y = s.p(x, y); X -= l / 2
            for c, w in zip(t, W): s.d.text((X, Y + hc / 2), c, font=f, fill=coul, anchor="ls"); X += w

        def arc(s, t, f, coul, R, a0, a1, bas=False):
            """capitales reparties entre les angles a0 (premiere lettre) et a1 (derniere), leur milieu sur le rayon R ; bas : tetes des lettres vers le centre."""
            W = [f.getlength(c) for c in t]; H = f.getbbox("H", anchor="ls"); hc = H[3] - H[1]; k = int(f.size * 1.5); sg = 1 if a1 > a0 else -1; tot = abs(rad(a1 - a0)) * R * q; esp = (tot - sum(W)) / (len(t) - 1); u = 0.0
            for c, w in zip(t, W):
                m = rad(a0) + sg * (u + w / 2) / (R * q); u += w + esp
                if c == " ": continue
                g = Image.new("RGBA", (2 * k, 2 * k), coul[:3] + (0,)); ImageDraw.Draw(g).text((k, k + hc / 2), c, font=f, fill=coul, anchor="ms"); g = g.rotate(math.degrees(m) + (90 if bas else -90), Image.BICUBIC); X, Y = s.p(R * math.cos(m), R * math.sin(m)); s.im.alpha_composite(g, (round(X - k), round(Y - k)))

        def garde(s, nom): s.im.resize((round(s.l * PPP), round(s.h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))

    pol = lambda r, a: (r * math.cos(rad(a)), r * math.sin(rad(a)))

    # ---- placard 19 : TURN TO OPEN, secteur blanc derriere la cuvette, fleche noire vers le haut ; centre des arcs a 0,925 po a gauche du centre de l'etiquette
    t = Toile(.86, 1.94, o=(-.925, 0)); R = 1.33; t.secteur(.567 * R, R, -45.6, 45.6, blanc); t.secteur(.567 * R, R, -45.6, 45.6, (120, 120, 118, 255), .010)
    ax = [(-34, .068), (-27, .060), (-20, .051), (-12, .043), (-4, .037), (4, .032), (11, .024), (18, .012)]; t.poly([pol(.686 * R + w * .62, a) for a, w in ax] + [pol(.686 * R - w * .62, a) for a, w in ax[::-1]], noir)      # hampe qui s'amincit
    t.poly([pol(.683 * R, 36.5), pol(.772 * R, 16.8), pol(.672 * R, 18.6), pol(.620 * R, 14.8)], noir); t.arc("TURN TO OPEN", police(A, .096), noir, .884 * R, -27.5, 33.5, bas=True); t.garde("pc_tourner_ouvrir")

    # ---- PUSH, grave au bout du levier exterieur, en arc devant le pivot
    t = Toile(.80, .36, o=(0, -.62)); t.arc("PUSH", police(B, .140), (34, 35, 38, 255), .625, 119, 61); t.garde("pc_pousser")

    # ---- placard 22 : PULL & TURN, quart de couronne ; centre des arcs a (-1,135 ; -1,20) du centre de l'etiquette
    t = Toile(2.68, 2.66, o=(-1.135, -1.20)); R, r, a1, ac = 2.45, 1.88, 74.0, 44.0; m = (R + r) / 2; t.secteur(r, R, -2, ac, blanc); t.secteur(r, R, -2, ac + 1, rouge, .022); t.secteur(r, R, ac, a1 + .5, rouge)
    t.poly([pol(m, 93), pol(R + .10, a1), pol(r - .10, a1)], rouge); f = police(B, .285); t.arc("PULL", f, blanc, m - .01, 74.0, ac + 1.8); t.arc("& TURN", f, rouge, m - .01, ac - 2.2, .6); t.garde("pc_tirer_tourner")

    # ---- placard 22 : HOLD TO UNLOCK, fleche vers le bouton
    L, h = 2.60, .37; t = Toile(L, h); x0, y1 = -L / 2 + .012, h / 2 - .012; xt, xc = x0 + .098 * L, x0 + .40 * L; t.poly([(xc, -y1), (L / 2 - .012, -y1), (L / 2 - .012, y1), (xc, y1)], blanc); t.trait([(xc, -y1 + .006), (L / 2 - .018, -y1 + .006), (L / 2 - .018, y1 - .006), (xc, y1 - .006)], .012, rouge)
    t.poly([(x0, 0), (xt, y1), (xc, y1), (xc, -y1), (xt, -y1)], rouge); f = police(B, .158); t.texte((xt + xc) / 2 - .01, 0, "HOLD", f, blanc, .012); t.texte((xc + L / 2) / 2 - .012, 0, "TO UNLOCK", f, rouge, .010); t.garde("pc_tenir_deverrouiller")

    # ---- placard 20 : PRESS TO CLOSE / THE DOOR, lettres claires a meme la peinture autour du bouton exterieur : ni disque ni couronne [P] F-HAHF, N330KT
    t = Toile(1.73, 1.73); R = .865; f = police(A, .142); t.arc("PRESS TO CLOSE", f, blanc, .787 * R, 169, 11); t.arc("THE DOOR", f, blanc, .787 * R, 221, 319, bas=True); t.garde("pc_fermer_dehors")

    # ---- placard 21 : CLOSE DOOR, lettres noires en demi-cercle sous le bouton de la cabine
    t = Toile(1.90, 1.90); t.arc("CLOSE DOOR", police(A, .165), noir, .745, 203, 337, bas=True); t.garde("pc_fermer_dedans")


if __name__ == "__main__":
    import sys; dessine(sys.argv[1])
