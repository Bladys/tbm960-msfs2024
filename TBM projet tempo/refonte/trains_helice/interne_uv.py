# -*- coding: utf-8 -*-
"""place prise par le mecanisme interne (HELICE_INTERNE) sur la planche HELICE, et part partagee avec les pieces visibles"""
import json, sys, numpy as np
from PIL import Image, ImageDraw
D = "../../cockpit_d/integration/projet/model/"; TY = {5123: "<u2", 5125: "<u4", 5126: "<f4", 5121: "u1", 5122: "<i2", 5120: "i1"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def lit(f):
    j = json.load(open(D + f, encoding="utf-8")); b = open(D + j["buffers"][0]["uri"], "rb").read(); im = Image.new("L", (1024, 1024)); d = ImageDraw.Draw(im); n = 0; mats = {}
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; dt = np.dtype(TY[a["componentType"]]); c = NC[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = v.get("byteStride") or dt.itemsize * c
        r = np.ndarray((a["count"], c), dt, b, o, (p, dt.itemsize)).astype(float); q = a["componentType"]; return r / {5122: 32767., 5123: 65535., 5120: 127., 5121: 255.}[q] if a.get("normalized") else r
    for m in j["meshes"]:
        for p in m["primitives"]:
            mat = j["materials"][p["material"]]["name"]; T = acc(p["indices"])[:, 0].astype(int).reshape(-1, 3); mats[mat] = mats.get(mat, 0) + len(T)
            if "CONE" in mat: continue
            U = acc(p["attributes"]["TEXCOORD_0"]) % 1.000001
            for t in U[T] * 1024: d.polygon([tuple(x) for x in t], fill=255)
    print(f, mats, [i.get("uri") for i in j.get("images", [])][:4]); return np.asarray(im) > 0
A = lit("TBM960_HELICE_LOD0.gltf"); B = lit("TBM960_HELICE_INTERNE_LOD0.gltf"); print("planche HELICE : visible %.0f %%, interne %.0f %%, les deux a la fois %.0f %%, libre %.0f %%" % (100 * A.mean(), 100 * B.mean(), 100 * (A & B).mean(), 100 * (~(A | B)).mean()))
