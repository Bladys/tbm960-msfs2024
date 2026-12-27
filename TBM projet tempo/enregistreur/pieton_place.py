s = open("Pieton.cs", encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
r('// Pieton.exe <duree s> [pas s]\n', '// Pieton.exe <duree s> [pas s]            suit\n// Pieton.exe place x z cap                 pose le personnage (cap par rapport a l\'avion : 0 = vers l\'avant, 90 = vers la droite de l\'avion)\n')
r('    static double[] A = new double[6]', '    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);\n    static double[] A = new double[6]')
r('        double duree = double.Parse(a[0], C)', '''        bool place = a[0] == "place"; double px = 0, pz = 0, pc = 0; if (place) { px = -double.Parse(a[1], C); pz = double.Parse(a[2], C); pc = double.Parse(a[3], C); a = new string[] { "2.5", "0.5" }; }
        SimConnect_AddToDataDefinition(h, 3, "PLANE LATITUDE", "degrees", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(h, 3, "PLANE LONGITUDE", "degrees", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(h, 4, "PLANE HEADING DEGREES TRUE", "degrees", 4, 0, 0xFFFFFFFF);
        double duree = double.Parse(a[0], C)''')
r('            if (va && vp && (DateTime.Now', '''            if (place && va && vp)
            {
                place = false; double k = A[3] * Math.PI / 180, dn = pz * Math.Cos(k) - px * Math.Sin(k), de = pz * Math.Sin(k) + px * Math.Cos(k);
                SimConnect_SetDataOnSimObject(h, 3, 0xFFFFFF80, 0, 1, 16, new double[] { A[0] + dn / 111120, A[1] + de / (111120 * Math.Cos(A[0] * Math.PI / 180)) });
                SimConnect_SetDataOnSimObject(h, 4, 0xFFFFFF80, 0, 1, 8, new double[] { (A[3] + pc + 720) % 360 });
            }
            if (va && vp && (DateTime.Now''')
open("Pieton.cs", "w", encoding="utf-8", newline="\n").write(s)
