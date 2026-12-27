L = []
def r(a, b): L.append((a, b))
r('''    d = cam.data; d.sensor_fit = "HORIZONTAL"; d.sensor_width = 36; d.shift_x = d.shift_y = 0
''', '''    d = cam.data; d.sensor_fit = "HORIZONTAL"; d.sensor_width = 36; d.shift_x = d.shift_y = 0
    if isinstance(c, dict) and "photo" in c:                                        # camera d'une photo calee, cadre autour d'un point de l'avion ; a mettre a cote de la photo avec cote_photo.py
        q = PH[c["photo"]]; R3 = np.array(q["R"]); e = R3 @ (np.array(c["centre"], float) - q["pos"]); z = abs(e[2]); w = float(c["large"]) * q["f"] / z; W, H = c.get("px", [1200, 900]); k = w / W; cx, cy = q["w"] / 2, q["h"] / 2; x0, y0 = cx + q["f"] * e[0] / z - w / 2, cy + q["f"] * e[1] / z - H * k / 2
        VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); M = (VB3 @ Matrix(q["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(q["pos"])) * IN; cam.matrix_world = M; d.lens = q["f"] / w * 36; d.shift_x = .5 - (cx - x0) / w; d.shift_y = ((cy - y0) - H * k / 2) / w
        CADRES[NOM[0]] = dict(photo=c["photo"], x0=x0, y0=y0, k=k, W=W, H=H); json.dump(CADRES, open(os.path.join(DI, OP.get("prefixe", "") + "cadres.json"), "w")); return (W, H)
''')
r('''def pose_cam(c):
''', '''PH = json.load(open(os.path.join(R, "avion", "src", "fuselage", "photos_fus.json"), encoding="utf-8"))["cameras"]; CADRES, NOM = {}, [""]


def pose_cam(c):
''')
r('''    t = pose_cam(v["cam"]); W, H =''', '''    NOM[0] = nom; t = pose_cam(v["cam"]); W, H =''')
