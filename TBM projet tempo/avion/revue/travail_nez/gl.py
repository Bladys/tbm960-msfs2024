import json, sys, numpy as np, os
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/model/"
T = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
class G:
    def __init__(s, f):
        s.j = json.load(open(D + f, encoding="utf-8")); s.b = [open(D + b["uri"], "rb").read() for b in s.j["buffers"]]
    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); t = T[a["componentType"]]; n = N[a["type"]]; st = v.get("byteStride", 0) or np.dtype(t).itemsize * n; raw = np.frombuffer(s.b[v["buffer"]], np.uint8, count=st * (a["count"] - 1) + np.dtype(t).itemsize * n, offset=o)
        r = np.lib.stride_tricks.as_strided(raw, (a["count"], np.dtype(t).itemsize * n), (st, 1)).copy().view(t).reshape(a["count"], n); return r
if __name__ == "__main__":
    g = G(sys.argv[1]); print(g.j.keys()); print([n.get("name") for n in g.j["nodes"]][:60]); m = g.j["meshes"][0]; print(json.dumps(m)[:900]); print(json.dumps(g.j["accessors"][:6])[:700]); print(g.j.get("extensionsUsed"))
