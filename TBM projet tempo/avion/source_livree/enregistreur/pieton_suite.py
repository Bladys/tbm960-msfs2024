s = open("Pieton.cs", encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
r('    static int Main(string[] a)\n    {\n', '''    static IntPtr H; static readonly CultureInfo K = CultureInfo.InvariantCulture;
    static void Lit(int ms)
    {
        DateTime lim = DateTime.Now.AddMilliseconds(ms);
        while (DateTime.Now < lim) { IntPtr p; uint t; if (SimConnect_GetNextDispatch(H, out p, out t) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); continue; } if (Marshal.ReadInt32(p, 8) == 8) { uint r = (uint)Marshal.ReadInt32(p, 12); double[] v = r == 1 ? A : P; for (int i = 0; i < 6; i++) v[i] = BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 40 + 8 * i)); if (r == 1) va = true; else vp = true; } }
    }
    static double[] Ou() { double N = (P[0] - A[0]) * 111120, E = (P[1] - A[1]) * 111120 * Math.Cos(A[0] * Math.PI / 180), c = A[3] * Math.PI / 180; return new double[] { -(E * Math.Cos(c) - N * Math.Sin(c)), N * Math.Cos(c) + E * Math.Sin(c) }; }
    // chaque ligne : libelle | x | z ; le personnage y est pose, la touche de marche est tenue par ailleurs, et l'on note son trajet
    static int Suite(string[] a)
    {
        SimConnect_AddToDataDefinition(H, 3, "PLANE LATITUDE", "degrees", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(H, 3, "PLANE LONGITUDE", "degrees", 4, 0, 0xFFFFFFFF); Lit(700); double T = a.Length > 2 ? double.Parse(a[2], K) : 5;
        foreach (string l in System.IO.File.ReadAllLines(a[1]))
        {
            if (l.Trim() == "" || l.StartsWith("#")) continue; string[] m = l.Split('|'); double px = -double.Parse(m[1], K), pz = double.Parse(m[2], K), k = A[3] * Math.PI / 180, dn = pz * Math.Cos(k) - px * Math.Sin(k), de = pz * Math.Sin(k) + px * Math.Cos(k);
            SimConnect_SetDataOnSimObject(H, 3, 0xFFFFFF80, 0, 1, 16, new double[] { A[0] + dn / 111120, A[1] + de / (111120 * Math.Cos(A[0] * Math.PI / 180)) }); Lit(150);
            StringBuilder b = new StringBuilder(); double[] q = Ou(), av = q; double chemin = 0; int N = (int)(T / .5); for (int i = 0; i < N; i++) { Lit(500); double[] w = Ou(); double d = Math.Sqrt((w[0] - q[0]) * (w[0] - q[0]) + (w[1] - q[1]) * (w[1] - q[1])); chemin += d; if (i == N - 3) av = w; q = w; b.Append(string.Format(K, " ({0:0.00} {1:0.00})", w[0], w[1])); }
            double der = Math.Sqrt((q[0] - av[0]) * (q[0] - av[0]) + (q[1] - av[1]) * (q[1] - av[1]));
            Console.WriteLine(string.Format(K, "{0,-34} {1}  fin x {2:0.00} z {3:0.00}, derniere seconde {4:0.00} m, chemin {5:0.0} m{6}", m[0].Trim(), der < .12 ? "ARRETE" : der < 1.2 ? "GLISSE" : "LIBRE ", q[0], q[1], der, chemin, b)); Console.Out.Flush();
        }
        SimConnect_Close(H); return 0;
    }
    static int Main(string[] a)
    {
''')
r('        bool place = a[0] == "place";', '        if (a[0] == "suite") { H = h; return Suite(a); }\n        bool place = a[0] == "place";')
open("Pieton.cs", "w", encoding="utf-8", newline="\n").write(s)
