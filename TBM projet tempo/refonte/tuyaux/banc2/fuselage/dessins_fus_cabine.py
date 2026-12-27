# -*- coding: utf-8 -*-
"""Etiquettes et marquages du module cabine. TAILLES (nom : largeur, hauteur en pouces) est lue par pieces_fus_cabine.py ; dessine(dossier) ecrit un PNG par nom (Python et Pillow, hors de Blender).
Textes : planche, pylone et coffret d'apres les figures 7.3 a 7.9 du manuel PIM TBM 960 ; consignes d'apres sa section 2.9 (numero de consigne indique). Tout est redessine.
Coordonnees des dessins : pouces, origine au centre de l'etiquette, x dans le sens de lecture, y vers le haut."""
import os, math

E = 3                                                # surechantillonnage
K_INC, K_PLA, K_PYL = 1.0966, 1.161, 1.0213          # longueur vraie sur le bas incline de la planche, sur le coffret de plafond, sur le pylone
TAILLES = dict(
    train=(2.73, 3.58), ecs=(2.98, 4.76), horametre=(6.25, 1.65), degivrage=(6.25, 1.10), degivrage_bas=(6.25, .50), voyants=(1.30, 1.36), colonne_g=(1.08, 2.84), colonne_d=(1.08, 2.84), cb_light=(1.90, 2.50), afcs=(10.6, 1.25), touches_h=(8.75, .27), touches_b=(5.40, .24), touche_at=(.46, .24),
    homesafe=(2.80, 1.14), usage_homesafe=(2.42, .58), parc=(1.92, 1.20), statique=(.84, .76), air_dyn=(1.01, .81), usb_d=(.80, .96), prof=(.64, 2.70), gaz_max_g=(.50, .24), gaz_max_d=(.50, .24), gaz_ral_g=(.50, .24), gaz_ral_d=(.50, .24), gaz_rev_g=(.50, .24), gaz_rev_d=(.50, .24),
    aileron=(1.62, 1.26), volets=(.80, 1.90), feather=(1.30, .22), feather_g=(.20, 1.26), feather_d=(.20, 1.26), selecteur=(3.70, 3.70), train_secours=(2.60, 1.16), coffret=(20.4, .96), elt_bas=(2.10, .22), test=(.44, .20), phares=(.50, .78), feux_marche=(.34, .80), lumieres=(1.10, 1.10), lum_marche=(.34, .80), gen_reset=(1.38, .80), source=(.46, .70), generateur=(.50, .70), moteur=(.40, .80),
    allumage=(.60, .20), pompe=(.46, .80), carburant=(.60, .20), demarreur=(.50, .70), trims=(.56, .78), elt=(1.60, 1.80), oxy_av=(1.00, 1.72), oxy_ar=(1.00, 1.72), haut_parleur=(7.10, 7.10), masques_g=(2.50, .30), masques_d=(2.50, .30), tablette=(5.10, .30), fumer=(1.18, 1.18),
    cent_kg=(3.36, 1.68), filet=(3.00, 1.714), badge_g=(2.40, .52), badge_d=(2.40, .52), t_auto=(.50, .40), t_arret=(.50, .40), t_marche=(.50, .40), t_micro=(.56, .50), t_norm=(.56, .56), t_lvl=(.50, .50), t_alarme=(.78, .30), t_avert=(.78, .30))

#   noms des disjoncteurs equipes, figure 7.9.3 du manuel (page 7.9.12) : une bande par rang ; cle : ordonnee du rang dans le releve de disjoncteurs() ; (abscisse du releve, nom, | entre les lignes)
DISJ = {240: [(195, "ESS. BUS TIE"), (343, "AP SERVOS"), (424, "FLAPS"), (506, "AIL TRIM"), (589, "RUD TRIM"), (671, "LDG GEAR")],
        398: [(209, "ESS|BUS 1"), (280, "PFD 1"), (347, "COM 1"), (412, "GPS/|NAV 1"), (479, "ADC 1"), (581.5, "ENGINE AIRFRAME|"), (548, "1"), (615, "2"), (715.5, "FUEL GAGE|"), (682, "1"), (749, "2"), (806, "FADEC|CH.A")],
        500: [(209, "ESS|BUS 2"), (280, "PASS|MASKS"), (347, "STBY|INSTR"), (412, "AUDIO"), (479, "TOUCH|CTRL 1"), (548, "XPDR 1"), (615, "AHRS 1"), (682, "LDG|SIG"), (749, "CPCS|PWR1"), (806, "CAB|BLEED")],
        624: [(210, "AP CTRL"), (281, "PFD 2"), (348, "COM 2"), (413, "GPS/|NAV 2"), (480, "ADC 2"), (548, "XPDR 2"), (807, "IGNITION")],
        717: [(210, "AIRFRAME|DE ICE"), (281, "INERT|DE ICE"), (348, "R WS|DE ICE"), (413, "PITOT L"), (480, "TOUCH|CTRL 2"), (615, "AHRS 2"), (680, "STROBE|LIGHT")],
        835: [(280, "PROP|DE ICE"), (347, "ICE|LIGHT"), (412, "FLAPS|SIG"), (479, "AIR|COND"), (548, "CPCS|PWR2"), (615, "A/C|COMP"), (682, "NAV/RECOG|LIGHT"), (749, "CABIN|DOORS"), (807, "FADEC|CH.B")],
        931: [(281, "MFD"), (348, "CABIN"), (413, "PANEL|LIGHT"), (480, "TAS"), (548, "WXR"), (683, "LDG|CONT")],
        1053: [(281, "OXYGEN|PRESS"), (348, "L WS|DE ICE"), (413, "PITOT R|& STALL"), (548, "RADIO|ALTI"), (683, "FUEL|SEL"), (749, "AUX|BP")],
        1159: [(281, "EMER|LIGHT"), (348, "GND|CLR"), (413, "ACCESS"), (480, "EPS"), (617, "TAXI|LIGHT"), (683, "LH LDG|LIGHT"), (749, "RH LDG|LIGHT")]}
BUS = [(374, "ESS BUS 1"), (482, "ESS BUS 2"), (621, "BUS 1"), (900, "BUS 2"), (1024, "BUS 3"), (1142, "BATT BUS")]          # le long du bord oblique, lus de haut en bas : ordonnee du releve, nom
S_DISJ = .00836                                      # pouces par point du releve
bande_disj = lambda y: (.5 * (DISJ[y][0][0] + max(x for x, _ in DISJ[y])), y + .4065 / S_DISJ if y == 240 else y - .342 / S_DISJ)          # milieu de la bande d'un rang : noms au-dessus des poussoirs, au-dessous pour le premier rang
TAILLES.update({"disj_%d" % y: (round((max(x for x, _ in L) - L[0][0]) * S_DISJ + (.80 if y == 240 else .64), 3), .14 if y == 240 else .30) for y, L in DISJ.items()}, disj_bus=(7.30, .15))


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); POL = r"C:\Windows\Fonts"
    noir, blanc, gris, jaune, rouge, bleu, vert = (20, 20, 22, 255), (238, 238, 234, 255), (120, 122, 126, 255), (238, 190, 22, 255), (196, 24, 28, 255), (40, 110, 200, 255), (40, 190, 90, 255)
    A, B, N = "arial.ttf", "arialbd.ttf", "ARIALNB.TTF"; N = N if os.path.exists(os.path.join(POL, N)) else B

    class Toile:
        def __init__(s, nom, ppp=220, k=1.0):
            s.nom, s.ppp, s.q, s.k = nom, ppp, ppp * E * k, k; s.l, s.h = (v / k for v in TAILLES[nom]); s.im = Image.new("RGBA", (round(s.l * s.q), round(s.h * s.q)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.F = {}

        def pol(s, nom, pouces):
            """police dont les capitales ont la hauteur demandee, en pouces"""
            if (nom, pouces) not in s.F: f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); s.F[nom, pouces] = ImageFont.truetype(os.path.join(POL, nom), max(6, round(pouces * s.q * 1000 / (b[3] - b[1]))))
            return s.F[nom, pouces]

        def p(s, x, y): return ((x + s.l / 2) * s.q, (s.h / 2 - y) * s.q)

        def poly(s, L, coul): s.d.polygon([s.p(*c) for c in L], fill=coul)

        def trait(s, L, ep=.022, coul=blanc, ferme=False):
            L = [s.p(*c) for c in L]; L = L + [L[0]] if ferme else L; s.d.line(L, fill=coul, width=max(1, round(ep * s.q)), joint="curve"); r = ep * s.q / 2
            for x, y in L: s.d.ellipse((x - r, y - r, x + r, y + r), fill=coul)

        def rond(s, x, y, r, fond=None, coul=None, ep=0.0): a, b = s.p(x - r, y + r), s.p(x + r, y - r); s.d.ellipse((*a, *b), fill=fond, outline=coul, width=max(1, round(ep * s.q)) if coul else 0)

        def cadre(s, x0, y0, x1, y1, r=0.0, coul=blanc, ep=.022, fond=None): a, b = s.p(min(x0, x1), max(y0, y1)), s.p(max(x0, x1), min(y0, y1)); s.d.rounded_rectangle((*a, *b), r * s.q, outline=coul, width=max(1, round(ep * s.q)) if coul else 0, fill=fond)

        def larg(s, t, h, f=N): return s.pol(f, h).getlength(t) / s.q

        def texte(s, x, y, t, h=.095, coul=blanc, ancre="m", f=N, lmax=None):
            """capitales : y au milieu de leur hauteur ; plusieurs lignes separees par / ; lmax : largeur a ne pas depasser"""
            L = t.split("/") if "//" not in t else [t.replace("//", "/")]
            for i, u in enumerate(L):
                h_ = h if not lmax or s.larg(u, h, f) <= lmax else h * lmax / s.larg(u, h, f); fo = s.pol(f, round(h_, 4)); b = fo.getbbox("H", anchor="ls"); hc = b[3] - b[1]; w = fo.getlength(u); X_, Y_ = s.p(x, y + ((len(L) - 1) / 2 - i) * h * 1.42); X_ -= w * {"l": 0, "m": .5, "r": 1}[ancre]; s.d.text((X_, Y_ + hc / 2), u, font=fo, fill=coul, anchor="ls")

        def vert(s, x, y, t, h=.09, coul=blanc, f=N):
            """texte vertical, lu de bas en haut"""
            fo = s.pol(f, h); b = fo.getbbox("H", anchor="ls"); hc = b[3] - b[1]; w = int(fo.getlength(t)) + 8; g = Image.new("RGBA", (w, int(hc * 2.2)), coul[:3] + (0,)); ImageDraw.Draw(g).text((4, hc * 1.6), t, font=fo, fill=coul, anchor="ls"); g = g.rotate(90, expand=True); X_, Y_ = s.p(x, y); s.im.alpha_composite(g, (max(0, round(X_ - g.width * .5)), max(0, round(Y_ - g.height / 2))))

        def arc(s, t, h, cx, cy, R, demi, coul=blanc, f=N, milieu=90.0, dedans=False):
            """capitales centrees sur le rayon R, reparties sur +/- demi degres autour de l'angle milieu ; dedans : lues par le bas du cercle"""
            fo = s.pol(f, h); W = [fo.getlength(c) for c in t]; tot = sum(W); esp = max(0.0, (2 * math.radians(demi) * R * s.q - tot) / max(1, len(t) - 1)); sg = 1 if dedans else -1; a = math.radians(milieu) - sg * (tot + esp * (len(t) - 1)) / 2 / (R * s.q); b = fo.getbbox("H", anchor="ls"); hc = b[3] - b[1]; k = int(fo.size * 1.6)
            for c, w in zip(t, W):
                m = a + sg * w / 2 / (R * s.q); a += sg * (w + esp) / (R * s.q)
                if c == " ": continue
                g = Image.new("RGBA", (2 * k, 2 * k), coul[:3] + (0,)); ImageDraw.Draw(g).text((k, k + hc / 2), c, font=fo, fill=coul, anchor="ms"); g = g.rotate(math.degrees(m) + (90 if dedans else -90), Image.BICUBIC); X_, Y_ = s.p(cx + R * math.cos(m), cy + R * math.sin(m)); s.im.alpha_composite(g, (max(0, round(X_ - k)), max(0, round(Y_ - k))))

        def courbe(s, cx, cy, r, a0, a1, ep=.03, coul=blanc): s.trait([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)], ep, coul)

        def titre(s, x0, y0, x1, y1, t, h=.095, ep=.022, bas=False, ouvert=False):
            """cadre dont un trait horizontal est interrompu par son titre"""
            w = s.larg(t, h) / 2 + .06 if t else 0; m = (x0 + x1) / 2; yt, yo = (y0, y1) if bas else (y1, y0); s.trait([(m - w, yt), (x0, yt)] + ([] if ouvert else [(x0, yo), (x1, yo), (x1, yt)]) + ([(m + w, yt)] if not ouvert else []), ep)
            if ouvert: s.trait([(x0, yo), (x1, yo), (x1, yt), (m + w, yt)], ep)
            if t: s.texte(m, yt, t, h)

        def garde(s): s.im.resize((round(s.l * s.k * s.ppp), round(s.h * s.k * s.ppp)), Image.LANCZOS).save(os.path.join(dossier, "cab_" + s.nom + ".png"))

    inc = lambda xc, yc: (lambda x, y: (-(x - xc), (y - yc) * K_INC)); pan = lambda xc, yc: (lambda x, y: (-(x - xc), y - yc)); pla = lambda xc, yc: (lambda x, y: (-(x - xc), (y - yc) * K_PLA)); pyl = lambda xc, ac: (lambda x, a: (-(x - xc), (a - ac) * K_PYL))

    # ---- LANDING GEAR (figure 7.4 du manuel)
    t = Toile("train"); q = inc(9.015, 6.765); a, b = q(10.33, 5.23), q(7.70, 8.29); t.titre(*a, *b, "LANDING GEAR", .12)
    t.texte(*q(9.72, 6.27), "CHECK/DOWN", .085); t.texte(*q(9.66, 5.74), "LIGHT/TEST", .085); t.texte(*q(7.93, 7.92), "UP", .12); t.texte(*q(7.91, 5.70), "DN", .12); t.garde()
    t = Toile("voyants", 200); q = inc(9.16, 7.43)
    for s_, x, y in (("N", 9.18, 7.86), ("L", 9.60, 7.46), ("R", 8.77, 7.46)): x, y = q(x, y); t.texte(x, y, s_, .15, noir, f=B)
    x, y = q(9.15, 6.99); t.texte(x, y, "GEAR UNSAFE", .13, rouge, f=B, lmax=1.12); t.garde()

    # ---- pressurisation et climatisation (figures 7.10)
    t = Toile("ecs"); q = inc(5.97, 6.745); t.titre(*q(7.42, 7.10), *q(4.52, 8.87), "PRESSURIZATION", .10); t.titre(*q(7.42, 4.62), *q(4.52, 6.95), "ECS", .10); t.texte(*q(6.63, 8.62), "DUMP", .11); t.texte(*q(5.15, 8.52), "BLEED", .11); t.texte(*q(5.56, 8.10), "AUTO", .085); t.texte(*q(5.58, 7.50), "OFF//RST", .085)
    for xc, s_ in ((6.61, "FAN"), (5.29, "TEMP")): t.texte(*q(xc, 6.79), s_, .10)
    c = q(6.61, 6.13); t.courbe(*c, .46, 155, -32, .028); t.courbe(*c, .46, 205, 268, .028); t.texte(c[0] - .56, c[1] - .20, "AUTO", .070); t.texte(c[0] - .02, c[1] - .56, "OFF", .070)
    for g, r in ((152, .045), (90, .065), (38, .085), (-28, .110)):                                                  # helices, de plus en plus grandes
        x, y = c[0] + (.52 + r * .6) * math.cos(math.radians(g)), c[1] + (.50 + r * .3) * math.sin(math.radians(g))
        for k in range(4): b = math.radians(90 * k + 20); t.poly([(x, y), (x + r * math.cos(b), y + r * math.sin(b)), (x + r * math.cos(b + .75), y + r * math.sin(b + .75))], blanc)
    c = q(5.29, 6.13); t.courbe(*c, .50, 212, 92, .055, bleu); t.courbe(*c, .50, 88, -32, .055, rouge)
    t.texte(*q(6.50, 5.42), "CABIN CTRL", .095); x, y = q(5.25, 5.42); t.trait([(x - .22, y - .09), (x - .13, y + .10), (x + .13, y + .10), (x + .22, y - .09)], .02, ferme=True)
    for k in (-1, 0, 1): t.trait([(x + k * .10, y - .06), (x + k * .10 + .03, y), (x + k * .10 - .02, y + .06)], .014)
    t.garde()

    # ---- horametre et masque
    t = Toile("horametre", 180); q = inc(18.025, 8.05); t.cadre(*q(20.72, 7.80), *q(20.12, 8.30), .06); t.texte(*q(19.42, 8.52), "DISPLAY", .095); x0, y0 = q(19.72, 8.42); x1, y1 = q(16.72, 7.48); t.trait([(x0, y0 - .08), (x0, y1), (x1, y1), (x1, y0 + .06), (x0 + .72, y0 + .06)], .022); t.texte(*q(17.92, 7.36), "HOUR METER", .10); t.texte(*q(15.95, 8.62), "MICRO//MASK", .095); t.garde()

    # ---- degivrage (figure 7.13)
    t = Toile("degivrage", 180); q = inc(18.025, 6.60); w = t.larg("DE ICE SYSTEM", .12) / 2 + .07; m = -(18.03 - 18.025); y = q(0, 7.00)[1]
    for x, k in ((20.98, -1), (15.08, 1)): t.trait([(m + k * w, y), q(x, 7.00), q(x, 6.0)], .022)
    t.texte(m, y, "DE ICE SYSTEM", .12); t.trait([q(20.10, 6.62), q(16.50, 6.62), q(16.50, 6.0)], .022)
    for x, s_ in ((20.58, "ICE/LIGHT"), (19.13, "INERT/SEP"), (18.37, "AIRFRAME/DE ICE"), (17.63, "PROP/DE ICE"), (16.88, "WIND/SHIELD")): t.texte(*q(x, 6.33), s_, .082, lmax=.70)
    t.texte(*q(15.80, 6.38), "PITOT L-R/& STALL HTR", .082, lmax=1.05); t.garde()
    t = Toile("degivrage_bas", 180); q = inc(18.025, 4.80); t.trait([q(20.98, 5.2), q(20.98, 4.62), q(15.08, 4.62), q(15.08, 5.2)], .022); t.trait([q(20.10, 4.98), q(16.50, 4.98), q(16.50, 5.2)], .022); t.garde()

    # ---- colonnes : inverseur d'affichage, calage altimetrique
    for c in "gd":
        t = Toile("colonne_" + c); k = 1 if c == "g" else -1; q = lambda x, y: (-k * (x - 20.01), y - 14.09); t.texte(*q(20.02, 15.36), "DISPLAY", .105); t.texte(*q(20.05, 14.30), "BACKUP", .105); t.texte(*q(20.05, 13.94), "BARO", .105); t.texte(*q(20.08, 12.80), "PUSH STD", .095, lmax=.94); t.garde()
    t = Toile("cb_light"); q = pan(20.48, 11.42); t.texte(*q(20.42, 12.48), "CB LIGHT", .10); t.texte(*q(20.95, 12.10), "ON", .085); t.texte(*q(20.95, 11.90), "OFF", .085); t.texte(*q(20.50, 11.20), "SEATS HTRS/MASTER", .095); t.texte(*q(20.98, 10.74), "OFF", .085); t.texte(*q(20.98, 10.50), "ON", .085); t.garde()

    # ---- commande du pilote automatique (figure 7.3.4) : fond, puis textes des touches
    t = Toile("afcs", 180); q = pan(-.645, 19.055)
    for x in (1.90, 1.14, -.33, -4.68): t.trait([q(x, 19.70), q(x, 18.40)], .020)
    for x, s_, u in ((3.96, "HDG", "PUSH SYNC"), (2.43, "CRS1", "PUSH DIR"), (-.84, "ALT SEL", "PUSH SYNC"), (-5.24, "CRS2", "PUSH DIR"), (-3.55, "", "PUSH IAS-MACH")): t.texte(*q(x, 19.37), s_, .100); t.texte(*q(x, 18.475), u, .045)
    t.texte(*q(-3.55, 19.59), "SPD", .095); t.texte(*q(-3.24, 19.45), "FMS", .070); t.texte(*q(-3.88, 19.45), "MAN", .070); t.texte(*q(-2.86, 19.52), "DN", .075); t.texte(*q(-2.86, 18.60), "UP", .075); t.trait([q(-2.86, 19.40), q(-2.86, 18.72)], .012); x, y = q(-2.45, 19.09); t.cadre(x - .165, y - .56, x + .165, y + .56, 0, blanc, .035)
    x, y = q(4.42, 19.29); t.rond(x, y, .045, blanc); x, y = q(1.53, 19.09); t.rond(x, y, .05, blanc); t.garde()
    t = Toile("touches_h", 220); q = pan(-.175, 19.62)
    for x, s_ in ((3.94, "HDG"), (3.21, "APR"), (2.40, "NAV"), (1.53, "FD"), (.77, "AP"), (.06, "YD"), (-.84, "ALT"), (-1.71, "VS"), (-4.29, "FLC")): x, y = q(x, 19.62); t.texte(x, y, s_, .105 if s_ not in ("AP", "YD") else .080); [t.cadre(x - .16, y - .075, x + .16, y + .075, 0, blanc, .014) for k in (0,) if s_ in ("AP", "YD")]
    t.garde(); t = Toile("touches_b", 220); q = pan(.75, 18.55)
    for x, s_ in ((3.21, "BC"), (1.53, "BANK"), (.42, "XFR"), (-1.71, "VNV")): t.texte(*q(x, 18.55), s_, .100)
    t.garde(); t = Toile("touche_at"); t.cadre(-.16, -.075, .16, .075, 0, blanc, .014); t.texte(0, 0, "AT", .080); t.garde()

    # ---- HomeSafe (figure 7.3.4) : consigne, arc et nom autour du bouton, pictogramme ; consigne 32
    t = Toile("homesafe"); q = pan(-.04, 22.63); t.texte(*q(.93, 22.62), "PRESS/AND/HOLD", .085); c = q(-.04, 22.66); t.courbe(*c, .520, -28, 208, .030); t.arc("HOMESAFE", .105, *c, .525, 52, blanc, B, 270, True)
    x, y = q(-1.06, 22.60); t.rond(x, y, .285, None, blanc, .026); t.poly([(x - .23, y - .045), (x + .23, y - .045), (x + .04, y - .005), (x + .035, y + .03), (x - .035, y + .03), (x - .04, y - .005)], blanc); t.rond(x, y + .10, .05, None, blanc, .022); t.trait([(x - .19, y + .17), (x - .06, y + .12)], .05); t.poly([(x - .13, y - .22), (x + .13, y - .22), (x + .06, y - .13), (x - .06, y - .13)], blanc); t.garde()
    t = Toile("usage_homesafe", 260)
    for y, L in ((.17, (("USE OF ", N), ("HOMESAFE", B), (" FUNCTION", N))), (0, (("RESTRICTED TO SITUATIONS", N),)), (-.17, (("OF ", N), ("PILOT INCAPACITATION", B)))):
        x = -1.13
        for u, fo in L: t.texte(x, y, u, .105, f=fo, ancre="l"); x += t.larg(u, .105, fo)
    t.garde()

    # ---- frein de parc, prise statique de secours, air dynamique de secours (consigne 13), prises USB
    t = Toile("parc"); q = inc(11.60, 5.50); c = q(12.62, 5.20); t.courbe(*c, .82, 78, 4, .026); t.poly([(c[0] + .82, c[1] - .02), (c[0] + .74, c[1] + .12), (c[0] + .90, c[1] + .12)], blanc); t.texte(*q(11.52, 5.36), "ON", .10); t.texte(*q(11.12, 5.10), "PARK/BRAKE", .10, lmax=.62); t.garde()
    t = Toile("statique"); t.texte(0, .16, "ALTERNATE/STATIC/SOURCE", .090); t.texte(0, -.24, "PULL TO/ACTIVATE", .060); t.garde()
    t = Toile("air_dyn"); t.cadre(-.49, -.39, .49, .39, .05, None, 0, blanc); t.texte(0, .15, "EMERGENCY/RAM AIR", .125, rouge, f=B, lmax=.90); t.texte(.40, -.22, "PULL TO/OPEN", .080, rouge, ancre="r"); t.poly([(-.42, -.12), (-.42, -.32), (-.27, -.25)], rouge); t.garde()
    t = Toile("usb_d"); t.cadre(-.36, -.40, .36, .28, .05); t.texte(0, .39, "USB", .09); t.garde()

    # ---- pylone (consigne 6 et figure 7.6)
    t = Toile("prof"); q = pyl(2.68, -118.40); t.texte(*q(2.68, -117.31), "NOSE/DOWN", .105); x, y = q(2.68, -117.85); t.poly([(x - .10, y - .08), (x + .10, y - .08), (x, y + .09)], blanc); x, y = q(2.68, -118.98); t.poly([(x - .10, y + .08), (x + .10, y + .08), (x, y - .09)], blanc); t.texte(*q(2.68, -119.48), "NOSE/UP", .105); t.garde()
    for n in ("gaz_max_g", "gaz_max_d", "gaz_ral_g", "gaz_ral_d", "gaz_rev_g", "gaz_rev_d"):
        t = Toile(n); k = n[4:7]; t.texte(0, 0, {"max": "MAX", "ral": "IDLE", "rev": "REV"}[k], .105, lmax=.44); t.trait([(-.21, -.092), (.21, -.092)], .016)
        if k != "rev": t.trait([(-.21, .092), (.21, .092)], .016)
        t.garde()
    t = Toile("aileron"); q = pyl(2.17, -121.10); t.texte(*q(2.17, -120.62), "AILERON TRIM", .115); (x0, y0), (x1, y1) = q(2.95, -120.90), q(1.39, -121.68); t.trait([(x0 + .22, y0), (x0, y0), (x0, y1), (x1, y1), (x1, y0), (x1 - .22, y0)], .026); t.trait([(x0 + .42, y0), (x1 - .42, y0)], .026); t.texte(x0 + .32, y0, "L", .105); t.texte(x1 - .32, y0, "R", .105); t.garde()
    t = Toile("volets"); q = pyl(-2.32, -120.40)
    for a, s_ in ((-119.60, "UP"), (-120.16, "TO"), (-120.76, "LDG")): x, y = q(-2.24, a); t.texte(x, y, s_, .105); t.trait([(x - .16, y - .085), (x + .28, y - .085)], .012)
    t.texte(*q(-2.38, -121.18), "FLAPS", .105); t.garde()
    t = Toile("feather"); t.texte(0, 0, "GND FEATHER", .115); t.garde()
    for c, k in (("g", 1), ("d", -1)): t = Toile("feather_" + c); t.trait([(k * .085, -.60), (-k * .01, -.58), (-k * .05, -.50), (-k * .05, .56)], .022); t.garde()
    # selecteur de reservoir (consigne 7)
    # reperes en face des positions du bouton, mesures sur la figure 7.8.3 : L a 64,6 degres a gauche du haut, R a 64,8 a droite, OFF en bas ; contenances juste au-dessous de L et de R
    t = Toile("selecteur", 200); t.arc("FUEL TANK SELECTOR", .125, 0, 0, 1.60, 47, milieu=90)
    for m, s_ in ((154.6, "L"), (25.2, "R")): t.courbe(0, 0, 1.58, m - 6, m + 6, .25, blanc); t.arc(s_, .155, 0, 0, 1.58, 0, noir, B, m)
    for k in (-1, 1): t.texte(k * 1.60, .285, "553L", .082); t.trait([(k * 1.475, .200), (k * 1.725, .200)], .014); t.texte(k * 1.60, .110, "146", .082); t.texte(k * 1.60, -.030, "us gal", .068)
    P_ = lambda r, g: (r * math.cos(math.radians(g)), r * math.sin(math.radians(g)))
    t.courbe(0, 0, 1.56, 262, 278, .24, rouge); t.arc("OFF", .125, 0, 0, 1.56, 6.5, blanc, B, 270, True); t.courbe(0, 0, 1.56, 301, 344, .22, rouge); t.poly([P_(1.34, 300), P_(1.78, 300), P_(1.56, 286)], rouge); t.arc("PULL TO CLOSE", .098, 0, 0, 1.56, 20.5, blanc, B, 324, True); t.garde()
    # trappe de secours du train (consigne 10)
    t = Toile("train_secours"); t.poly([(-1.27, -.55), (.93, -.55), (1.27, 0), (.93, .55), (-1.27, .55)], blanc); t.trait([(-1.21, -.49), (.90, -.49), (1.20, 0), (.90, .49), (-1.21, .49)], .028, rouge, True)
    for y, u in ((.29, "LDG GEAR"), (0, "EMERGENCY"), (-.29, "ACCESS PULL")): t.texte(-1.08, y, u, .185, rouge, ancre="l", lmax=1.95)
    t.garde()

    # ---- coffret de plafond : bande des noms et des cadres (titres en bas), puis positions des leviers (hls_vyb, figures 7.9.2, 7.9.7, 7.9.8, 7.6.8, 7.8.2)
    t = Toile("coffret", 150); X_ = lambda x: 1.0 - x
    for x, s_ in ((8.72, "PULSE"), (8.08, "NAV"), (7.44, "STROBE"), (6.18, "PANEL"), (4.66, "CABIN"), (4.02, "ACCESS"), (.93, "SOURCE"), (-.40, "GENERATOR"), (-2.74, "ENGINE/MODE"), (-3.42, "IGNITION"), (-4.46, "AUX/BP"), (-5.21, "FUEL/SEL"), (-5.91, "SHIFT"), (-6.94, "STARTER")): t.texte(X_(x), .365 if "/" not in s_ else .305, s_, .085, lmax=.62 if x != -.40 else .85)
    for x0, x1, s_ in ((11.15, 6.89, "EXT LIGHTS"), (6.89, 3.44, "INT LIGHTS"), (3.44, -1.95, "ELECTRIC POWER"), (-1.95, -7.60, "ENGINE - FUEL"), (-7.60, -9.20, "AP - TRIMS")): a, b = X_(x0), X_(x1); m = (a + b) / 2; w = t.larg(s_, .085) / 2 + .06; t.trait([(a, -.385), (m - w, -.385)], .020); t.trait([(b, -.385), (m + w, -.385)], .020); t.texte(m, -.385, s_, .085)
    t.garde(); t = Toile("elt_bas"); t.trait([(-1.03, 0), (-.20, 0)], .020); t.trait([(.20, 0), (1.03, 0)], .020); t.texte(0, 0, "ELT", .085); t.garde()
    for n, L in (("test", ((0, "TEST"),)), ("phares", ((.32, "LDG"), (0, "TAXI"), (-.29, "OFF"))), ("feux_marche", ((.32, "ON"), (-.32, "OFF"))), ("lum_marche", ((.32, "ON"), (-.32, "OFF"))), ("source", ((.28, "GPU"), (0, "BATT"), (-.27, "OFF"))), ("generateur", ((.28, "ST-BY"), (0, "MAIN"), (-.27, "OFF"))), ("moteur", ((.32, "RUN"), (-.32, "OFF"))), ("pompe", ((.33, "AUTO"), (0, "ON"), (-.33, "OFF"))), ("demarreur", ((.28, "ON"), (.05, "ABORT"), (-.24, "OFF"))), ("trims", ((.32, "ON"), (0, "AP OFF"), (-.31, "OFF")))):
        t = Toile(n); [t.texte(0, y, s_, .080, lmax=TAILLES[n][0] - .04) for y, s_ in L]; t.garde()
    for y, L in DISJ.items():
        t = Toile("disj_%d" % y, 200); m = bande_disj(y)[0]
        for x, s_ in L:
            for i, u in enumerate(s_.split("|")): t.texte((x - m) * S_DISJ, 0 if y == 240 else (.0568 if i == 0 and "|" in s_ else -.0568), u.replace("/", "//"), .080, lmax=.50 if x not in (581.5, 195) else .85)
        t.garde()
    t = Toile("disj_bus", 200); [t.texte((y - 760) / 880 * 7.40, 0, s_, .095) for y, s_ in BUS]; t.garde()
    t = Toile("lumieres"); [t.courbe(0, 0, .44, a, a - 26, .075 - .0055 * i) for i, a in enumerate(range(236, -20, -24))]; t.garde()
    t = Toile("gen_reset"); t.texte(-.315, .335, "MAIN", .080); t.texte(.315, .335, "ST-BY", .080); t.texte(0, -.26, "GENERATOR/RESET", .085); t.garde()
    for n, s_ in (("allumage", "AUTO//ON"), ("carburant", "AUTO//MAN")): t = Toile(n); t.texte(0, 0, s_, .080, (210, 200, 120, 255), lmax=.56); t.garde()
    t = Toile("elt"); t.texte(-.08, .80, "ELT", .15, f=B); t.trait([(-.62, .74), (-.62, -.52)], .05)
    for y, s_ in ((.42, "ON"), (.06, "ARM"), (-.29, "TEST")): t.trait([(-.62, y), (-.52, y)], .03); t.texte(-.46, y, s_, .085, ancre="l")
    t.texte(0, -.70, "FOR AVIATION EMERGENCY/USE ONLY. UNLICENSED/OPERATION UNLAWFUL", .055, lmax=1.45); t.garde()
    # plaquettes d'oxygene du plafond (figure 7.11.1), lues la tete en arriere : haut du dessin vers l'arriere de l'avion
    t = Toile("oxy_av", 260); t.texte(-.33, .26, "OFF", .097); t.texte(-.34, -.43, "ON", .097); t.texte(-.115, -.65, "OXYGEN", .097); t.garde()
    t = Toile("oxy_ar", 260); t.texte(0, .77, "STBY", .097); t.texte(.02, -.77, "DEPLOY", .097); [t.texte(-.435, .54 - .1475 * i, c, .090) for i, c in enumerate("PASSENGER")]; [t.texte(.435, .355 - .148 * i, c, .090) for i, c in enumerate("OXYGEN")]; t.garde()

    # ---- grille du haut-parleur : trous dans un octogone
    t = Toile("haut_parleur", 100); a, b, c = 3.45, 1.95, 1.1; y = -1.98
    while y <= 1.99:
        x = -3.52
        while x <= 3.53:
            if abs(x) <= a and abs(y) <= b and abs(x) + abs(y) <= a + b - c: t.rond(x, y, .052, (26, 26, 28, 255))
            x += .22
        y += .22
    t.garde()

    # ---- cabine : masques (27), tablette (12), interdiction de fumer (11), soute (2), petit filet (3), volants
    for c in "gd": t = Toile("masques_" + c); t.texte(0, 0, "OXYGEN MASKS", .20, noir, f=B, lmax=2.4); t.garde()
    t = Toile("tablette", 240); t.cadre(-2.53, -.135, 2.53, .135, .05, noir, .014); t.texte(0, 0, "TABLE MUST BE STOWED DURING TAKE-OFF AND LANDING", .115, noir, f=A, lmax=4.85); t.garde()
    t = Toile("fumer", 240); t.rond(0, 0, .58, blanc, noir, .016); t.poly([(-.50, -.19), (.28, -.19), (.28, -.05), (-.50, -.05)], noir); [t.poly([(x, -.19), (x + w, -.19), (x + w, -.05), (x, -.05)], noir) for x, w in ((.32, .045), (.40, .06))]
    for k in (-1, 1): t.trait([(-.17, -.12 - .17 * k), (.17, -.12 + .17 * k)], .13, blanc)
    for k in (-1, 1): t.trait([(-.15, -.12 - .15 * k), (.15, -.12 + .15 * k)], .075, noir)
    t.trait([(.48, -.01), (.48, .08), (.44, .15), (.34, .17), (.27, .20), (.24, .27), (.18, .30)], .026, noir); t.trait([(.41, -.01), (.40, .06), (.34, .09), (.25, .10), (.18, .15), (.10, .20), (.03, .26), (.00, .34), (.04, .42), (.12, .44), (.17, .40)], .026, noir); t.garde()
    t = Toile("cent_kg", 180, .84); t.cadre(-1.96, -.96, 1.96, .96, .14, noir, .022, blanc); t.texte(-1.77, .70, "100 kg - 220 lbs MAXIMUM", .235, noir, ancre="l", f=N, lmax=3.55)
    for y, u in ((.37, "IT IS THE PILOT'S RESPONSIBILITY TO"), (.165, "CHECK THAT ALL THE BAGGAGE IS"), (-.04, "PROPERLY SECURED"), (-.42, "FOR LOADING INSTRUCTIONS SEE"), (-.625, "\"WEIGHT AND BALANCE DATA\" IN"), (-.83, "PILOT'S OPERATING HANDBOOK")): t.texte(-1.73, y, u, .135, noir, ancre="l", f=A, lmax=3.4)
    t.garde()
    t = Toile("filet", 180, .857); t.cadre(-1.73, -.98, 1.73, .98, 0, noir, .016, blanc); t.texte(-1.35, .82, "LOADING LIMITS FOR", .115, noir, ancre="l", f=A, lmax=1.36); t.texte(.13, .82, "SMALL CARGO NET", .115, noir, ancre="l", f=B, lmax=1.30); t.trait([(.13, .73), (1.43, .73)], .012, noir)
    t.trait([(-.73, .70), (.35, .68), (.85, .64), (.92, .37), (1.05, .25), (1.05, -.31), (.35, -.31), (.35, -.48), (-.75, -.48)], .014, noir); t.trait([(.35, .68), (.35, -.31)], .014, noir); t.trait([(-.55, -.48), (-.55, .20), (.13, .20), (.13, -.48)], .030, noir); [t.cadre(x, .25, x + .27, .55, .07, noir, .010) for x in (-.62, -.02)]
    t.texte(-.21, -.10, "80 Kg", .125, noir); t.texte(-.21, -.27, "(176 Lbs)", .075, noir, f=A); t.texte(.68, .23, "100 Kg", .125, noir); t.texte(.68, .07, "(220 Lbs)", .075, noir, f=A); t.texte(-1.16, .12, "FWD", .105, noir, f=A); t.trait([(-1.02, .02), (-1.34, .02)], .012, noir); t.poly([(-1.44, .02), (-1.34, .065), (-1.34, -.025)], noir)
    for y, u in ((-.58, "IT IS THE PILOT'S RESPONSIBILITY TO CHECK"), (-.675, "THAT ALL THE CARGO IS PROPERLY SECURED"), (-.81, "FOR LOADING INSTRUCTIONS REFER TO WEIGHT AND BALANCE"), (-.905, "SECTION OF PILOT'S OPERATING HANDBOOK")): t.texte(0, y, u, .062, noir, f=A, lmax=2.6)
    t.trait([(-1.1, -.742), (1.1, -.742)], .008, noir); t.garde()
    for c in "gd":                                                                                                   # monogramme TBM : lettres plates et penchees, contours en 844 unites de large
        t = Toile("badge_" + c, 260); w = lambda L: [((x - 1452) * 2.24 / 844, (82 - y) * 2.24 / 844) for x, y in L]
        t.poly(w([(1043, 30), (1307, 30), (1294, 62), (1181, 62), (1152, 134), (1110, 134), (1139, 62), (1030, 62)]), blanc)
        t.poly(w([(1331, 30), (1568, 30), (1582, 36), (1587, 47), (1581, 64), (1556, 80), (1565, 88), (1566, 99), (1558, 117), (1540, 134), (1288, 134)]), blanc); [t.poly(w(L), (0, 0, 0, 0)) for L in ([(1370, 56), (1528, 56), (1532, 62), (1526, 69), (1365, 69)], [(1354, 94), (1512, 94), (1516, 100), (1510, 107), (1349, 107)])]
        t.poly(w([(1578, 134), (1610, 52), (1620, 37), (1634, 30), (1728, 30), (1744, 42), (1762, 30), (1858, 30), (1870, 36), (1874, 48), (1840, 134), (1798, 134), (1823, 74), (1820, 63), (1810, 60), (1774, 60), (1762, 66), (1731, 134), (1690, 134), (1713, 76), (1712, 64), (1702, 60), (1664, 60), (1650, 66), (1620, 134)]), blanc); t.garde()

    # ---- textes des touches lumineuses
    for n, s_, c, h in (("t_auto", "AUTO", bleu, .13), ("t_arret", "OFF", blanc, .13), ("t_marche", "ON", vert, .15), ("t_micro", "MICRO/MASK", noir, .11), ("t_norm", "NORM", blanc, .13), ("t_lvl", "LVL", blanc, .16), ("t_alarme", "WARNING", noir, .13), ("t_avert", "CAUTION", noir, .13)): t = Toile(n); t.texte(0, 0, s_, h, c, f=B, lmax=TAILLES[n][0] - .06); t.garde()
