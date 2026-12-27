// Rangement d'ilots UV dans un rectangle, au plus serre : chaque ilot est pose a sa vraie forme (trous compris), dans l'un de quatre sens, le plus pres possible du bord de depart. csc /o+ /platform:x64 rangement.cs   (C# 5, compilateur livre avec Windows)
//   rangement <entree> <sortie> <large> <haut> <cellule> <marge> <fils> <essais>
// entree : int32 n, puis par ilot int32 t et t fois 6 float32 (triangles, en unites quelconques, deja multiplies par leur densite voulue). large, haut, cellule, marge en pixels ; marge : espace garde autour de chaque ilot, donc deux marges entre deux ilots.
// sortie : float32 echelle (pixels par unite), puis par ilot 4 float32 : sens (0 a 3 quarts de tour), decalage x et y en pixels, 0.  Un point p devient  R(sens) p * echelle + decalage, dans le rectangle.
using System; using System.IO; using System.Diagnostics; using System.Collections.Generic; using System.Threading; using System.Threading.Tasks;
static class Rangement
{
    static int n, W, H, G, mots, fils; static float cel, marge; static float[][] T; static float[][] bo;   // bo : boite de chaque ilot, par sens
    class Masque { public int l, h, mm; public ulong[] b; public float dx, dy; public int plein; }
    static Masque Trace(float[] t, int sens, float s)
    {
        // sens : quart de tour direct ; coordonnees tournees, mises a l'echelle, posees contre (marge, marge)
        float x0 = 1e30f, y0 = 1e30f, x1 = -1e30f, y1 = -1e30f; int k = t.Length / 2; float[] p = new float[t.Length];
        for (int i = 0; i < k; i++) { float x = t[2 * i] * s, y = t[2 * i + 1] * s, u = sens == 0 ? x : sens == 1 ? -y : sens == 2 ? -x : y, v = sens == 0 ? y : sens == 1 ? x : sens == 2 ? -y : -x; p[2 * i] = u; p[2 * i + 1] = v; if (u < x0) x0 = u; if (v < y0) y0 = v; if (u > x1) x1 = u; if (v > y1) y1 = v; }
        Masque m = new Masque(); m.dx = marge - x0; m.dy = marge - y0; m.l = Math.Max(1, (int)Math.Ceiling((x1 - x0 + 2 * marge) / cel - 1e-4)); m.h = Math.Max(1, (int)Math.Ceiling((y1 - y0 + 2 * marge) / cel - 1e-4)); m.mm = (m.l + 63) / 64; m.b = new ulong[m.h * m.mm];
        for (int q = 0; q < k; q += 3)
        {
            float ax = p[2 * q] + m.dx, ay = p[2 * q + 1] + m.dy, bx = p[2 * q + 2] + m.dx, by = p[2 * q + 3] + m.dy, cx = p[2 * q + 4] + m.dx, cy = p[2 * q + 5] + m.dy, ymin = Math.Min(ay, Math.Min(by, cy)) - marge, ymax = Math.Max(ay, Math.Max(by, cy)) + marge; int r0 = Math.Max(0, (int)Math.Floor(ymin / cel + 1e-4f)), r1 = Math.Min(m.h - 1, (int)Math.Ceiling(ymax / cel - 1e-4f) - 1);
            for (int r = r0; r <= r1; r++)
            {
                float lo = r * cel - marge, hi = (r + 1) * cel + marge, xa = 1e30f, xb = -1e30f; Bande(ax, ay, bx, by, lo, hi, ref xa, ref xb); Bande(bx, by, cx, cy, lo, hi, ref xa, ref xb); Bande(cx, cy, ax, ay, lo, hi, ref xa, ref xb); if (xb < xa) continue;
                int c0 = Math.Max(0, (int)Math.Floor((xa - marge) / cel + 1e-4f)), c1 = Math.Min(m.l - 1, (int)Math.Ceiling((xb + marge) / cel - 1e-4f) - 1); if (c1 < c0) c1 = c0; for (int c = c0; c <= c1; c++) m.b[r * m.mm + (c >> 6)] |= 1UL << (c & 63);
            }
        }
        return m;
    }
    static void Bande(float ax, float ay, float bx, float by, float lo, float hi, ref float xa, ref float xb)
    {
        if (ay > by) { float t = ax; ax = bx; bx = t; t = ay; ay = by; by = t; } if (by < lo || ay > hi) return; float u = ax, v = bx; if (by - ay > 1e-9f) { if (ay < lo) u = ax + (bx - ax) * (lo - ay) / (by - ay); if (by > hi) v = ax + (bx - ax) * (hi - ay) / (by - ay); } xa = Math.Min(xa, Math.Min(u, v)); xb = Math.Max(xb, Math.Max(u, v));
    }
    // plages de cellules pleines de chaque rangee du masque : debut, longueur
    static int[][] Plages(Masque m) { int[][] R = new int[m.h][]; List<int> L = new List<int>(); for (int r = 0; r < m.h; r++) { L.Clear(); int c = 0; while (c < m.l) { while (c < m.l && (m.b[r * m.mm + (c >> 6)] >> (c & 63) & 1) == 0) c++; if (c >= m.l) break; int d = c; while (c < m.l && (m.b[r * m.mm + (c >> 6)] >> (c & 63) & 1) == 1) c++; L.Add(d); L.Add(c - d); } R[r] = L.ToArray(); } return R; }
    static void Decale(ulong[] a, int o, int k, ulong[] d, int M) { int q = k >> 6, r = k & 63; for (int i = 0; i < M; i++) { ulong v = i + q < M ? a[o + i + q] : ~0UL; if (r != 0) { ulong w = i + q + 1 < M ? a[o + i + q + 1] : ~0UL; v = (v >> r) | (w << (64 - r)); } d[i] = v; } }      // a decale de k cellules vers la gauche ; hors du rectangle : occupe
    // premiere place libre a partir de la rangee y0 ; rend -1 si aucune, sinon y * 65536 + x
    static long Place(ulong[] occ, Masque m, int[][] R, int[] ordre, int y0, int borne)
    {
        int gh = H / (int)cel, gl = W / (int)cel; long best = -1; object cle = new object(); int stop = Math.Min(gh - m.h, borne); if (y0 > stop || m.l > gl) return -1; int bloc = 24, nb = (stop - y0) / bloc + 1, trouve = int.MaxValue; ParallelOptions po = new ParallelOptions(); po.MaxDegreeOfParallelism = fils;
        Action<int> f = delegate(int b)
        {
            if (b > Volatile.Read(ref trouve)) return; ulong[] A = new ulong[mots], D = new ulong[mots], E = new ulong[mots];
            for (int y = y0 + b * bloc; y <= Math.Min(stop, y0 + b * bloc + bloc - 1); y++)
            {
                for (int i = 0; i < mots; i++) A[i] = 0; bool plein = false;
                for (int e = 0; e < m.h && !plein; e++)
                {
                    int r = ordre[e]; int[] p = R[r]; int o = (y + r) * mots;
                    for (int q = 0; q < p.Length; q += 2)
                    {
                        Decale(occ, o, p[q], D, mots); int fait = 1, L = p[q + 1]; while (fait < L) { int k = Math.Min(fait, L - fait); Decale(D, 0, k, E, mots); for (int i = 0; i < mots; i++) D[i] |= E[i]; fait += k; } plein = true; for (int i = 0; i < mots; i++) { A[i] |= D[i]; if (A[i] != ~0UL) plein = false; } if (plein) break;
                    }
                }
                if (plein) continue; int x = -1; for (int i = 0; i < mots && x < 0; i++) if (A[i] != ~0UL) { ulong v = ~A[i]; int c = 0; while ((v & 1) == 0) { v >>= 1; c++; } x = i * 64 + c; }
                if (x < 0 || x + m.l > gl) continue; lock (cle) { if (b < trouve || (b == trouve && (best < 0 || y < best >> 16))) { trouve = b; best = ((long)y << 16) | (uint)x; } } return;
            }
        };
        if (nb < 3 || fils < 2) { for (int b = 0; b < nb && trouve == int.MaxValue; b++) f(b); } else Parallel.For(0, nb, po, f); return best;
    }
    static int[] Ordre(Masque m, int[][] R) { int[] o = new int[m.h], c = new int[m.h]; for (int i = 0; i < m.h; i++) { o[i] = i; int s = 0; for (int q = 1; q < R[i].Length; q += 2) s += R[i][q]; c[i] = -s; } if (m.h > 3) { List<int> L = new List<int>(); bool[] vu = new bool[m.h]; foreach (int i in new int[] { 0, m.h - 1, m.h / 2, m.h / 4, 3 * m.h / 4 }) if (!vu[i]) { vu[i] = true; L.Add(i); } Array.Sort(c, o); foreach (int i in o) if (!vu[i]) L.Add(i); return L.ToArray(); } return o; }
    static float[] Range(float s, int[] ordre, out float haut)
    {
        ulong[] occ = new ulong[(H / (int)cel) * mots]; int gl = W / (int)cel; for (int y = 0; y < H / (int)cel; y++) for (int c = gl; c < mots * 64; c++) occ[y * mots + (c >> 6)] |= 1UL << (c & 63);
        float[] sortie = new float[n * 4]; Dictionary<long, int> depart = new Dictionary<long, int>(); int fond = 0; haut = 0;
        foreach (int i in ordre)
        {
            long best = -1; int bs = 0; Masque bm = null; int borne = int.MaxValue / 2; float bcout = 1e30f; bool carre = false; Masque[] M = new Masque[4]; int ns = 4; float bl = bo[i][2] - bo[i][0], bh = bo[i][3] - bo[i][1]; if (T[i].Length <= 12 || Math.Max(bl, bh) * s < 24) ns = 2; if (Math.Abs(bl - bh) * s < cel && T[i].Length <= 12) carre = true; if (carre) ns = 1;
            for (int k = 0; k < ns; k++)
            {
                Masque m = Trace(T[i], k, s); if (m.l > gl || m.h > H / (int)cel) continue; int[][] R = Plages(m); long cle = ((long)(m.l / 3) << 32) | ((long)(m.h / 3) << 8) | (T[i].Length <= 12 ? 1u : 0u); int y0; if (!depart.TryGetValue(cle, out y0)) y0 = 0; long r = Place(occ, m, R, Ordre(m, R), y0, borne); if (r < 0) continue; int y = (int)(r >> 16); if (y > y0) depart[cle] = Math.Max(0, y - 6); float cout = y + m.h; if (cout < bcout) { bcout = cout; best = r; bs = k; bm = m; borne = Math.Max(0, y + m.h - 1); }
            }
            if (bm == null) return null; int by = (int)(best >> 16), bx = (int)(best & 0xffff);
            for (int r = 0; r < bm.h; r++) for (int w = 0; w < bm.mm; w++) { ulong v = bm.b[r * bm.mm + w]; if (v == 0) continue; int c = bx + w * 64, o = (by + r) * mots + (c >> 6), d = c & 63; occ[o] |= v << d; if (d != 0 && (c >> 6) + 1 < mots) occ[o + 1] |= v >> (64 - d); }
            sortie[4 * i] = bs; sortie[4 * i + 1] = bm.dx + bx * cel; sortie[4 * i + 2] = bm.dy + by * cel; fond = Math.Max(fond, by + bm.h);
        }
        haut = fond * cel; return sortie;
    }
    static void Main(string[] a)
    {
        Stopwatch t = Stopwatch.StartNew(); byte[] z = File.ReadAllBytes(a[0]); W = int.Parse(a[2]); H = int.Parse(a[3]); var ci = System.Globalization.CultureInfo.InvariantCulture; cel = float.Parse(a[4], ci); marge = float.Parse(a[5], ci); fils = int.Parse(a[6]); int essais = int.Parse(a[7]); mots = (W / (int)cel + 63) / 64;
        n = BitConverter.ToInt32(z, 0); T = new float[n][]; bo = new float[n][]; int o = 4; double aire = 0; float[] cle = new float[n]; int[] ordre = new int[n];
        for (int i = 0; i < n; i++)
        {
            int k = BitConverter.ToInt32(z, o); o += 4; T[i] = new float[k * 6]; Buffer.BlockCopy(z, o, T[i], 0, k * 24); o += k * 24; bo[i] = new float[] { 1e30f, 1e30f, -1e30f, -1e30f }; double s = 0;
            for (int q = 0; q < k * 3; q++) { float x = T[i][2 * q], y = T[i][2 * q + 1]; bo[i][0] = Math.Min(bo[i][0], x); bo[i][1] = Math.Min(bo[i][1], y); bo[i][2] = Math.Max(bo[i][2], x); bo[i][3] = Math.Max(bo[i][3], y); } for (int q = 0; q < k; q++) { float[] p = T[i]; int b = q * 6; s += Math.Abs((p[b + 2] - p[b]) * (p[b + 5] - p[b + 1]) - (p[b + 4] - p[b]) * (p[b + 3] - p[b + 1])) / 2; }
            aire += s; float l = bo[i][2] - bo[i][0], h = bo[i][3] - bo[i][1]; cle[i] = -(Math.Max(l, h) + .35f * Math.Min(l, h)); ordre[i] = i;
        }
        Array.Sort(cle, ordre); float haut, sup = (float)Math.Sqrt((double)W * H / Math.Max(aire, 1e-9)), g = sup * .84f; float[] R = null, best = null; float bon = 0, mauvais = sup * 1.05f; double tr = 0;
        for (int e = 0; e < essais; e++)
        {
            R = Range(g, ordre, out haut); Console.WriteLine("  essai {0} : {1:F3} pixels par unite, {2}, {3:F1} s", e, g, R == null ? "trop grand" : "tient sur " + haut.ToString("F0") + " lignes", t.Elapsed.TotalSeconds);
            if (R != null) { best = R; bon = g; tr = haut; double f = Math.Sqrt(H / Math.Max(haut, 1)); float s = (float)(g * Math.Min(1.06, Math.Max(1.004, 1 + .85 * (f - 1)))); g = s < mauvais * .997f ? s : (bon + mauvais) / 2; } else { mauvais = g; g = best == null ? g * .93f : (bon + mauvais) / 2; }
            if (best != null && mauvais / bon < 1.006f) break;
        }
        if (best == null) { Console.WriteLine("ECHEC : rien ne tient"); Environment.Exit(3); }
        using (BinaryWriter w = new BinaryWriter(File.Create(a[1]))) { w.Write(bon); foreach (float v in best) w.Write(v); } Console.WriteLine("{0} ilots, {1:F2} pixels par unite, rempli a {2:F1} %, {3:F1} s", n, bon, 100 * aire * bon * bon / ((double)W * H), t.Elapsed.TotalSeconds);
    }
}
