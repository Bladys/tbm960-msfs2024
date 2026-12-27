import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); import bpy; bpy.ops.wm.open_mainfile(filepath=sys.argv[i + 1]); me = bpy.data.objects["CHA_SOUDURES"].data; n = len(me.polygons) // 2
for k in (0, 1, 2, 3, 4, 5, 17, 26, 38, 41, 54, 66):
    for q in (k, k + n): c, N = me.polygons[q].center, me.polygons[q].normal; print(q, "x %7.1f h %6.1f a %6.1f  n %5.2f %5.2f %5.2f" % (c.x * 1000, c.z * 1000, -c.y * 1000, N.x, N.z, -N.y))
