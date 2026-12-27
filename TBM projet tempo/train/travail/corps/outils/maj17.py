# -*- coding: utf-8 -*-
"""Normales du bras : retire les normales lues sur le champ, marque les aretes vives par l'angle, puis normales ponderees."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("    o.data.set_sharp_from_angle(angle=math.radians(52)); AT.normales_ponderees(o); return o                                             # faces planes : les normales ponderees les gardent plates",
  "    return plates(o, 40)")
r('''def galbe(z0, r0, z1, r1, n=8):''', '''def plates(o, angle):
    """Pour une piece a grandes faces planes : normales ponderees par l'aire a la place de celles du champ, qui bavent sur les longs triangles des plats."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    for e in bm.edges: e.smooth = e.calc_face_angle(0) < math.radians(angle)
    if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
    vif = [not e.smooth for e in bm.edges]; bm.free(); a = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE"); a.data.foreach_set("value", vif); me.update(); AT.normales_ponderees(o); return o


def galbe(z0, r0, z1, r1, n=8):''')
r("import bpy\n", "import bpy, bmesh\n")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
