import json, sys, numpy as np
f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/modele_v2b/TBM960_COCKPIT_LOD0.gltf"; j = json.load(open(f, encoding="utf8")); print(j["buffers"][0], len(j["nodes"]), len(j["meshes"]))
def mat(n):
    M = np.eye(4)
    if "matrix" in n: return np.array(n["matrix"]).reshape(4, 4).T
    t = n.get("translation", (0, 0, 0)); q = n.get("rotation", (0, 0, 0, 1)); s = n.get("scale", (1, 1, 1)); x, y, z, w = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = R * np.array(s); M[:3, 3] = t; return M
par = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
def monde(i):
    M = mat(j["nodes"][i])
    while i in par: i = par[i]; M = mat(j["nodes"][i]) @ M
    return M
B = []
for i, n in enumerate(j["nodes"]):
    if "mesh" not in n: continue
    M = monde(i)
    for p in j["meshes"][n["mesh"]]["primitives"]:
        a = j["accessors"][p["attributes"]["POSITION"]]; lo, hi = np.array(a["min"]), np.array(a["max"]); c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); w = c @ M[:3, :3].T + M[:3, 3]; B.append((n["name"], j["materials"][p["material"]]["name"], w.min(0), w.max(0)))
if __name__ == "__main__":
    mo = sys.argv[1:]
    for n, m, a, b in B:
        c = (a + b) / 2
        if (not mo and .1 < c[0] < .62 and -.35 < c[1] < .55 and c[2] > -3.2) or any(q in n for q in mo): print("%-30s %-26s x %.3f %.3f y %.3f %.3f z %.3f %.3f" % (n[:30], m[7:33], a[0], b[0], a[1], b[1], a[2], b[2]))
