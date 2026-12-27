import bpy
p = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
    try: p.compute_device_type = t; p.get_devices(); print("GPU?", t, [d.name for d in p.devices if d.type == t])
    except Exception as e: print("GPU?", t, "indisponible", str(e)[:80])
