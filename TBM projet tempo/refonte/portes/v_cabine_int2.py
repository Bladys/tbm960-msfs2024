from cale_vrai import *
f = T + "fuselage/recherche/portes/cab960_porte.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size; K = np.load(ICI + "cam_cab960.npy")
def garde(n, m, V):
    c = V.mean(1)
    if n == "CABINE_MESH": return (c[:, 0] > .50) | (c[:, 1] > .62) | ((c[:, 0] > .44) & (c[:, 1] > .18))
    if n.startswith(("SIE_", "COCKPIT_SIE")): return np.zeros(len(V), bool)
    return np.ones(len(V), bool)
S = charge(["FUSELAGE"], {}, garde=garde); w = 1100; h = round(w * H / L); im, Q = rend(S, K, w, h, None, soleil=(-.5, .8, .2), force=.7); noms(S, Q, .01); cote(im, im0.resize((w, h), Image.LANCZOS), ICI + "cote_vrai960_cabine_dedans.png", ("nous, porte cabine fermee, dedans (rendu, sieges retires)", "vrai TBM 960 (image officielle Daher)"))
b = Image.open(T + "fuselage/recherche/portes/hahf_portes.jpg").convert("RGB").crop((1120, 210, 1330, 310)); a = np.asarray(b).astype(float) / 255; a = np.clip(a * 2.2, 0, 1) ** .6; Image.fromarray((a * 255).astype(np.uint8)).resize((1470, 700), Image.LANCZOS).save(ICI + "z_hahf_bosse.png")
