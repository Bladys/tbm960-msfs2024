import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    from lev3 import *; from cam980 import p980, r980; from cam330 import p330, r330; from camh3 import ph3
from PIL import Image, ImageDraw
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/"; R_ = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/portes/"
def arc(c, r, t0, t1): t = np.radians(np.linspace(t0, t1, 40)); a = c[0] + r * np.cos(t); y = c[1] + r * np.sin(t); return np.stack([x_fond(a) - .02, y, a], 1)
PULL = dict(c=(-127.56, 7.10), r=(1.38, 1.93), t=(7, 97)); HOLD = dict(c=(-124.52, 6.06), r=(1.12, 1.70), t=(0, 180))
B = (-124.52, 6.06)
def rad(c, r0, r1, t): t = np.radians(t); r = np.linspace(r0, r1, 6); a = c[0] + r * np.cos(t); return np.stack([x_fond(a) - .02, c[1] + r * np.sin(t), a], 1)
TI = np.array([[x_fond(-128.6) - .02, 7.10 + 1.84 * np.sin(np.radians(116.4)), -127.56 + 1.84 * np.cos(np.radians(116.4))]])
def tete(c, t): t = np.radians(t); u = np.array([np.cos(t), np.sin(t)]); v = np.array([-np.sin(t), np.cos(t)]); Q = np.array([c + 1.31 * u, c + 2.035 * u, c + 1.70 * u + .60 * v, c + 1.31 * u]); return np.stack([x_fond(Q[:, 0]) - .02, Q[:, 1], Q[:, 0]], 1)
S = [(arc(PULL["c"], PULL["r"][0], *PULL["t"]), "yellow"), (arc(PULL["c"], PULL["r"][1], *PULL["t"]), "yellow"), (arc(HOLD["c"], HOLD["r"][0], *HOLD["t"]), "lime"), (arc(HOLD["c"], HOLD["r"][1], *HOLD["t"]), "lime"), (rad(PULL["c"], 1.38, 1.93, 66), "yellow"), (rad(PULL["c"], 1.38, 1.93, 7), "yellow"), (tete(np.array(PULL["c"]), 97), "orange"), (rad(HOLD["c"], 1.12, 1.70, 120), "lime"), (rad(HOLD["c"], 1.12, 1.70, 0), "lime"), (rad(HOLD["c"], 1.12, 1.70, 180), "lime"), (np.c_[np.full(41, 23.40), arc(B, .92, 0, 360)[np.r_[np.arange(40), 0]][:, 1:]], "cyan"), (np.array([[x_fond(a) - .02, float(lim_face(a)), a] for a in np.linspace(-134, -119, 40)]), "red")]
im = Image.open(R_ + "t980_pilote_z.jpg").convert("RGB"); k = 5; c = (400, 600, 620, 790); z = im.crop(c).resize(((c[2] - c[0]) * k, (c[3] - c[1]) * k), 3).point(lambda v: int(255 * (v / 255) ** .7)); D = ImageDraw.Draw(z)
for P, co in S: D.line([((q[0] - c[0]) * k, (q[1] - c[1]) * k) for q in p980(P)], fill=co, width=2)
im = Image.open(R_ + "n330kt_ml_pil.jpg").convert("RGB"); k3 = 3.6; c = (0, 630, 460, 890); z3 = im.crop(c).resize((int((c[2] - c[0]) * k3), int((c[3] - c[1]) * k3)), 3); D = ImageDraw.Draw(z3); b0 = p330(np.array([[23.40, B[1], B[0]]]))[0]; dec = np.array([177, 772]) - b0; print("n330 decalage", dec)
for P, co in S: D.line([((q[0] + dec[0] - c[0]) * k3, (q[1] + dec[1] - c[1]) * k3) for q in p330(P)], fill=co, width=2)
im = Image.open(V + "hls_bas.jpg").convert("RGB"); k5 = 2.8; c = (600, 520, 1000, 780); zh = im.crop(c).resize((int((c[2] - c[0]) * k5), int((c[3] - c[1]) * k5)), 3); D = ImageDraw.Draw(zh); b0 = ph3(np.array([[23.40, B[1], B[0]]]))[0]; print("hls bouton", b0)
for P, co in S: D.line([((q[0] - c[0]) * k5, (q[1] - c[1]) * k5) for q in ph3(P)], fill=co, width=2)
W = max(z.width, z3.width, zh.width); o = Image.new("RGB", (z.width + zh.width + 8, z.height + z3.height + 8)); o.paste(z, (0, 0)); o.paste(zh, (z.width + 8, 0)); o.paste(z3, (0, z.height + 8)); o.save(V + "arcs.jpg", quality=88); print(o.size)
