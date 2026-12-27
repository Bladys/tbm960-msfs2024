import sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def patch(f, R):
    b = open(S + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(S + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
for f in ("geo.py", "fuselage/geo.py"):
    patch(f, [("        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)\n", "        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if any(len(e.link_faces) > 1 for e in f.edges)])      # une face sans voisine (aplat, lettre) garde le sens que la piece lui a donne\n")])
patch("fuselage/decoration.py", [
    ('("blanc", un(_poly(TRAIT, a, y)))', '("blanc", un(np.where(np.abs(x) < 9, _poly(TRAIT, a, y), -9)))'),
    ('L += [("rouge", w(FLAMME)), ', 'L += [("rouge", np.where(y > pied + .10, w(FLAMME), 0)), ')])
patch("fuselage/peindre_fus.py", [
    ("lisse = np.isin(num, [ORDRE.index(q) for q in PEINTES[:2]]); X = None", "lisse = np.isin(num, [ORDRE.index(q) for q in PEINTES[:2]]); X = None; bord = num == ORDRE.index(\"degivreur\") if \"degivreur\" in ORDRE else np.zeros(num.shape, bool)"),
    ("            nor[lisse] = (.5, .5, 1); ao[lisse]", "            nor[lisse | bord] = (.5, .5, 1); ao[lisse]")])
