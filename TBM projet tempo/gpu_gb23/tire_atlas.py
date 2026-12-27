import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/gpu_gb23")
from mesure import lis, D
from PIL import Image; import io
j, acc, B = lis(D + "Guinault_LOD0.glb")
for i in j["images"]:
    v = j["bufferViews"][i["bufferView"]]; o = v.get("byteOffset", 0); im = Image.open(io.BytesIO(B[o:o + v["byteLength"]])); im.convert("RGB").save("H:/TBM 980/TBM 960/TBM projet tempo/gpu_gb23/refs/%s.png" % i["name"]); print(i["name"], im.size)
