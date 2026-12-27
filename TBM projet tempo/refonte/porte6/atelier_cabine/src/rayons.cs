// Rayons : qui voit quoi ? Petit lanceur de rayons, sans carte graphique, a basse priorite. csc /o+ /platform:x64 rayons.cs   (C# 5, compilateur livre avec Windows)
//   rayons fuite <tri> <drapeaux> <sortie> <n1> <n2> <fils>            pour chaque triangle cible : combien de rayons partis de sa face atteignent l'exterieur (n1 essais, puis n2 de plus s'il n'y en a aucun)
//   rayons vues  <tri> <drapeaux> <sortie> <cameras> <cote> <fils>     pour chaque camera : quel triangle voit chaque pixel ; nombre de pixels par triangle ; derriere un triangle retire : rien (trou), ou une autre piece a plus de 5 cm (creux)
//   rayons oeil  <tri> <drapeaux> <sortie> <departs> <pas>,<marge>,<marge du ciel>,<n1>,<n2>,<6 bornes, une ou plusieurs fois> <fils> [corps]     pour chaque triangle cible : combien de rayons partis de sa face passent par une place ou un oeil peut aller (n1 essais, puis n2 de plus s'il n'y en a aucun). Ces places : carreaux de cote `pas` (m) reliees aux points de depart (int32 n, puis n fois 3 float32) a `marge` carreaux de toute face, sans sortir de leur boite (bornes x, y, z, le plus petit puis le plus grand) ; ou relies au ciel, a `marge du ciel` carreaux de toute face. [corps] : int32 par triangle, pieces solidaires ; une face jamais vue, cachee par son seul corps et dont aucun rayon ne traverse de poche fermee rend -1 : elle l'est quelle que soit la position des portes
//   rayons image <tri> <drapeaux> <sortie> <camera> <large>x<haut> <fils> [1 : sans les triangles retires]     une image : par pixel, triangle, position dans le triangle, distance
// tri : int32 n, puis n fois 9 float32. drapeaux : 1 octet par triangle : 1 deux faces, 2 n'arrete pas la vue, 4 cible, 8 retire (vues : compte a part), 16 absent du volume (oeil : il ne borne pas les places), 32 decor (oeil : il ne fixe pas la taille du volume). Une face vue de dos est transparente, comme dans le jeu.
using System; using System.IO; using System.Diagnostics; using System.Threading; using System.Threading.Tasks;
static class Rayons
{
    static float[] P; static byte[] F; static int N, nn; static int[] Ord, Na, Nc; static float[] B; static float[] Cx;
    static byte[] Lit(string f) { return File.ReadAllBytes(f); }
    static void Boite(int t, float[] lo, float[] hi) { for (int k = 0; k < 3; k++) { float a = P[t * 9 + k], b = P[t * 9 + 3 + k], c = P[t * 9 + 6 + k]; lo[k] = Math.Min(a, Math.Min(b, c)); hi[k] = Math.Max(a, Math.Max(b, c)); } }
    static void Arbre()
    {
        int m = 0; for (int i = 0; i < N; i++) if ((F[i] & 2) == 0) m++;
        Ord = new int[m]; m = 0; for (int i = 0; i < N; i++) if ((F[i] & 2) == 0) Ord[m++] = i;
        Cx = new float[N * 3]; float[] lo = new float[3], hi = new float[3]; for (int i = 0; i < N; i++) { Boite(i, lo, hi); for (int k = 0; k < 3; k++) Cx[i * 3 + k] = .5f * (lo[k] + hi[k]); }
        Na = new int[2 * m + 2]; Nc = new int[2 * m + 2]; B = new float[6 * (2 * m + 2)]; nn = 1; int[] sd = new int[256], sf = new int[256], sn = new int[256]; int sp = 0; sd[0] = 0; sf[0] = m; sn[0] = 0; sp = 1; const int G = 16;
        float[] bl = new float[G * 3], bh = new float[G * 3]; int[] bc = new int[G]; float[] cl = new float[3], ch = new float[3], nl = new float[3], nh = new float[3], ra = new float[G]; int[] rc = new int[G];
        while (sp > 0)
        {
            sp--; int d = sd[sp], f = sf[sp], n = sn[sp]; for (int k = 0; k < 3; k++) { nl[k] = cl[k] = 1e30f; nh[k] = ch[k] = -1e30f; }
            for (int i = d; i < f; i++) { int t = Ord[i]; Boite(t, lo, hi); for (int k = 0; k < 3; k++) { if (lo[k] < nl[k]) nl[k] = lo[k]; if (hi[k] > nh[k]) nh[k] = hi[k]; float c = Cx[t * 3 + k]; if (c < cl[k]) cl[k] = c; if (c > ch[k]) ch[k] = c; } }
            for (int k = 0; k < 3; k++) { B[n * 6 + k] = nl[k] - 1e-6f; B[n * 6 + 3 + k] = nh[k] + 1e-6f; }
            int na = f - d; if (na <= 4) { Na[n] = d; Nc[n] = na; continue; }
            int bax = -1, bco = 0; double best = 1e30;
            for (int k = 0; k < 3; k++)
            {
                float e = ch[k] - cl[k]; if (e < 1e-9f) continue; for (int q = 0; q < G; q++) { bc[q] = 0; for (int j = 0; j < 3; j++) { bl[q * 3 + j] = 1e30f; bh[q * 3 + j] = -1e30f; } }
                for (int i = d; i < f; i++) { int t = Ord[i]; int q = Math.Min(G - 1, (int)((Cx[t * 3 + k] - cl[k]) / e * G)); bc[q]++; Boite(t, lo, hi); for (int j = 0; j < 3; j++) { if (lo[j] < bl[q * 3 + j]) bl[q * 3 + j] = lo[j]; if (hi[j] > bh[q * 3 + j]) bh[q * 3 + j] = hi[j]; } }
                float[] xl = { 1e30f, 1e30f, 1e30f }, xh = { -1e30f, -1e30f, -1e30f }; int c = 0;
                for (int q = G - 1; q > 0; q--) { c += bc[q]; for (int j = 0; j < 3; j++) { xl[j] = Math.Min(xl[j], bl[q * 3 + j]); xh[j] = Math.Max(xh[j], bh[q * 3 + j]); } ra[q] = Aire(xl, xh); rc[q] = c; }
                xl[0] = xl[1] = xl[2] = 1e30f; xh[0] = xh[1] = xh[2] = -1e30f; c = 0;
                for (int q = 0; q < G - 1; q++) { c += bc[q]; for (int j = 0; j < 3; j++) { xl[j] = Math.Min(xl[j], bl[q * 3 + j]); xh[j] = Math.Max(xh[j], bh[q * 3 + j]); } if (c == 0 || rc[q + 1] == 0) continue; double s = Aire(xl, xh) * (double)c + ra[q + 1] * (double)rc[q + 1]; if (s < best) { best = s; bax = k; bco = q; } }
            }
            int mi;
            if (bax < 0) { if (na <= 16) { Na[n] = d; Nc[n] = na; continue; } mi = (d + f) / 2; }
            else { float e = ch[bax] - cl[bax]; int i = d, j = f - 1; while (i <= j) { int t = Ord[i]; if (Math.Min(G - 1, (int)((Cx[t * 3 + bax] - cl[bax]) / e * G)) <= bco) i++; else { Ord[i] = Ord[j]; Ord[j] = t; j--; } } mi = i; if (mi == d || mi == f) mi = (d + f) / 2; }
            int g = nn; nn += 2; Na[n] = g; Nc[n] = 0; sd[sp] = d; sf[sp] = mi; sn[sp++] = g; sd[sp] = mi; sf[sp] = f; sn[sp++] = g + 1;
        }
    }
    static float Aire(float[] l, float[] h) { float x = h[0] - l[0], y = h[1] - l[1], z = h[2] - l[2]; return x < 0 ? 0 : x * y + y * z + z * x; }
    static bool Passe(int n, float ox, float oy, float oz, float ix, float iy, float iz, float tm, out float te)
    {
        int b = n * 6; float a = (B[b] - ox) * ix, c = (B[b + 3] - ox) * ix; float t0 = a < c ? a : c, t1 = a < c ? c : a; a = (B[b + 1] - oy) * iy; c = (B[b + 4] - oy) * iy; float p = a < c ? a : c, q = a < c ? c : a; if (p > t0) t0 = p; if (q < t1) t1 = q;
        a = (B[b + 2] - oz) * iz; c = (B[b + 5] - oz) * iz; p = a < c ? a : c; q = a < c ? c : a; if (p > t0) t0 = p; if (q < t1) t1 = q; te = t0; return t1 >= Math.Max(t0, 0f) && t0 < tm;
    }
    // sens = -1 : rayon qui part de la cible vers l'oeil (un obstacle arrete la vue s'il montre sa face a l'oeil, donc touche de dos par ce rayon) ; +1 : rayon qui part de l'oeil. premier : cherche le plus proche, sinon le premier venu
    static int Touche(float ox, float oy, float oz, float dx, float dy, float dz, float tm, int sens, bool premier, int[] pile, ref float dist, byte saute = 0)
    {
        float ix = 1f / (Math.Abs(dx) < 1e-12f ? 1e-12f : dx), iy = 1f / (Math.Abs(dy) < 1e-12f ? 1e-12f : dy), iz = 1f / (Math.Abs(dz) < 1e-12f ? 1e-12f : dz); float te, tf; int sp = 0, n = 0, r = -1; if (!Passe(0, ox, oy, oz, ix, iy, iz, tm, out te)) return -1;
        while (true)
        {
            if (Nc[n] > 0)
            {
                for (int i = Na[n]; i < Na[n] + Nc[n]; i++)
                {
                    int t = Ord[i], b = t * 9; if ((F[t] & saute) != 0) continue; float ax = P[b], ay = P[b + 1], az = P[b + 2], ux = P[b + 3] - ax, uy = P[b + 4] - ay, uz = P[b + 5] - az, vx = P[b + 6] - ax, vy = P[b + 7] - ay, vz = P[b + 8] - az;
                    float px = dy * vz - dz * vy, py = dz * vx - dx * vz, pz = dx * vy - dy * vx, det = ux * px + uy * py + uz * pz; if ((F[t] & 1) == 0 && det * sens <= 0) continue; if (det > -1e-18f && det < 1e-18f) continue;
                    float inv = 1f / det, sx = ox - ax, sy = oy - ay, sz = oz - az, u = (sx * px + sy * py + sz * pz) * inv; if (u < -1e-5f || u > 1.00001f) continue; float qx = sy * uz - sz * uy, qy = sz * ux - sx * uz, qz = sx * uy - sy * ux, v = (dx * qx + dy * qy + dz * qz) * inv; if (v < -1e-5f || u + v > 1.00001f) continue;
                    float w = (vx * qx + vy * qy + vz * qz) * inv; if (w <= 1e-6f || w >= tm) continue; if (!premier) return t; tm = w; r = t;
                }
            }
            else
            {
                int g = Na[n]; bool a = Passe(g, ox, oy, oz, ix, iy, iz, tm, out te), c = Passe(g + 1, ox, oy, oz, ix, iy, iz, tm, out tf);
                if (a && c) { if (te <= tf) { pile[sp++] = g + 1; n = g; } else { pile[sp++] = g; n = g + 1; } continue; } if (a) { n = g; continue; } if (c) { n = g + 1; continue; }
            }
            if (sp == 0) break; n = pile[--sp]; if (premier && !Passe(n, ox, oy, oz, ix, iy, iz, tm, out te)) { while (sp > 0) { n = pile[--sp]; if (Passe(n, ox, oy, oz, ix, iy, iz, tm, out te)) goto suite; } break; suite:; }
        }
        dist = tm; return r;
    }
    static bool Libre(byte v, int seuil) { int d = v & 15; return d == 0 || d > seuil; }
    static void Va(byte[] V, int i, byte m, int seuil, int[] file, ref int nf) { if ((V[i] & m) == 0 && Libre(V[i], seuil)) { V[i] |= m; file[nf++] = i; } }
    static uint Al(ref uint s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
    static float Af(ref uint s) { return (Al(ref s) >> 8) * (1f / 16777216f); }
    static void Main(string[] a)
    {
        Stopwatch h = Stopwatch.StartNew(); byte[] z = Lit(a[1]); N = BitConverter.ToInt32(z, 0); P = new float[N * 9]; Buffer.BlockCopy(z, 4, P, 0, N * 36); z = null; F = Lit(a[2]); if (F.Length != N) throw new Exception("drapeaux"); Arbre(); GC.Collect(); Console.WriteLine("{0} triangles, {1} noeuds, {2:F1} s", N, nn, h.Elapsed.TotalSeconds);
        ParallelOptions po = new ParallelOptions(); po.MaxDegreeOfParallelism = int.Parse(a[6]);
        if (a[0] == "fuite")
        {
            int n1 = int.Parse(a[4]), n2 = int.Parse(a[5]); ushort[] R = new ushort[N * 2]; int[] C = new int[N]; int nc = 0; for (int i = 0; i < N; i++) if ((F[i] & 4) != 0) C[nc++] = i; long tot = 0;
            Parallel.For(0, (nc + 511) / 512, po, delegate(int bloc)
            {
                int[] pile = new int[256]; long c = 0; float dist = 0;
                for (int q = bloc * 512; q < Math.Min(nc, bloc * 512 + 512); q++)
                {
                    int t = C[q], b = t * 9; float ux = P[b + 3] - P[b], uy = P[b + 4] - P[b + 1], uz = P[b + 5] - P[b + 2], vx = P[b + 6] - P[b], vy = P[b + 7] - P[b + 1], vz = P[b + 8] - P[b + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-14f) continue; nx /= l; ny /= l; nz /= l;
                    float ex, ey, ez; if (Math.Abs(nz) < .9f) { ex = ny; ey = -nx; ez = 0; } else { ex = 0; ey = nz; ez = -ny; } l = (float)Math.Sqrt(ex * ex + ey * ey + ez * ez); ex /= l; ey /= l; ez /= l; float fx = ny * ez - nz * ey, fy = nz * ex - nx * ez, fz = nx * ey - ny * ex; uint s = (uint)(t * 2654435761u) | 1u; Al(ref s); Al(ref s); bool deux = (F[t] & 1) != 0;
                    for (int passe = 0; passe < 2; passe++)
                    {
                        int k = 0, nr = passe == 0 ? n1 : n2; if (passe == 1 && R[t * 2] > 0) break;
                        for (int i = 0; i < nr; i++)
                        {
                            float r1 = Af(ref s), r2 = Af(ref s); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; } r1 = .01f + .98f * r1; r2 = .01f + .98f * r2; float co = (i + Af(ref s)) / nr, si = (float)Math.Sqrt(1 - co * co); double ph = 2 * Math.PI * Af(ref s); float x = si * (float)Math.Cos(ph), y = si * (float)Math.Sin(ph); float sg = deux && (Al(ref s) & 1) == 0 ? -1f : 1f; co *= sg;
                            float dx = ex * x + fx * y + nx * co, dy = ey * x + fy * y + ny * co, dz = ez * x + fz * y + nz * co, ox = P[b] + ux * r1 + vx * r2 + nx * sg * 3e-5f, oy = P[b + 1] + uy * r1 + vy * r2 + ny * sg * 3e-5f, oz = P[b + 2] + uz * r1 + vz * r2 + nz * sg * 3e-5f; c++;
                            if (Touche(ox, oy, oz, dx, dy, dz, 30f, -1, false, pile, ref dist) < 0) k++;
                        }
                        R[t * 2 + passe] = (ushort)Math.Min(65535, k);
                    }
                }
                Interlocked.Add(ref tot, c);
            });
            byte[] o = new byte[N * 4]; Buffer.BlockCopy(R, 0, o, 0, o.Length); File.WriteAllBytes(a[3], o); Console.WriteLine("{0} cibles, {1:N0} rayons, {2:F1} s", nc, tot, h.Elapsed.TotalSeconds);
        }
        else if (a[0] == "oeil")
        {
            byte[] c = Lit(a[4]); int ns = BitConverter.ToInt32(c, 0); float[] S = new float[ns * 3]; Buffer.BlockCopy(c, 4, S, 0, ns * 12); string[] pm = a[5].Split(','); System.Globalization.CultureInfo ci = System.Globalization.CultureInfo.InvariantCulture; float pas = float.Parse(pm[0], ci); int marge = int.Parse(pm[1]), ciel = Math.Max(marge, int.Parse(pm[2])), n1 = int.Parse(pm[3]), n2 = int.Parse(pm[4]); int nb = (pm.Length - 5) / 6; int[] bo = new int[6 * nb];
            float[] lo = { 1e30f, 1e30f, 1e30f }, hi = { -1e30f, -1e30f, -1e30f }; for (int i = 0; i < N * 9; i++) { if ((F[i / 9] & 32) != 0) continue; int k = i % 3; if (P[i] < lo[k]) lo[k] = P[i]; if (P[i] > hi[k]) hi[k] = P[i]; }
            float bx = lo[0] - .3f, by = lo[1] - .3f, bz = lo[2] - .3f; int gx = (int)((hi[0] - bx + .3f) / pas) + 1, gy = (int)((hi[1] - by + .3f) / pas) + 1, gz = (int)((hi[2] - bz + .3f) / pas) + 1, gyz = gy * gz; byte[] V = new byte[gx * gyz];      // quatre premiers bits : 1 matiere, 2 a un carreau d'elle, 3 a deux... 0 au-dela de `ciel` ; 64 : relie aux departs ; 128 : relie au ciel
            for (int k = 0; k < 6 * nb; k++) bo[k] = (int)((float.Parse(pm[5 + k], ci) - (k % 3 == 0 ? bx : k % 3 == 1 ? by : bz)) / pas);
            Parallel.For(0, (N + 1023) / 1024, po, delegate(int bloc)
            {
                for (int t = bloc * 1024; t < Math.Min(N, bloc * 1024 + 1024); t++)
                {
                    if ((F[t] & 16) != 0) continue; int b = t * 9; float ux = P[b + 3] - P[b], uy = P[b + 4] - P[b + 1], uz = P[b + 5] - P[b + 2], vx = P[b + 6] - P[b], vy = P[b + 7] - P[b + 1], vz = P[b + 8] - P[b + 2], wx = vx - ux, wy = vy - uy, wz = vz - uz; double l = Math.Sqrt(Math.Max(ux * ux + uy * uy + uz * uz, Math.Max(vx * vx + vy * vy + vz * vz, wx * wx + wy * wy + wz * wz))); int n = Math.Max(1, (int)Math.Ceiling(l / (pas * .6)));
                    for (int i = 0; i <= n; i++) for (int j = 0; i + j <= n; j++) { float r1 = (float)i / n, r2 = (float)j / n, qx = (P[b] + ux * r1 + vx * r2 - bx) / pas, qy = (P[b + 1] + uy * r1 + vy * r2 - by) / pas, qz = (P[b + 2] + uz * r1 + vz * r2 - bz) / pas; if (qx < 0 || qy < 0 || qz < 0 || qx >= gx || qy >= gy || qz >= gz) continue; V[(int)qx * gyz + (int)qy * gz + (int)qz] = 1; }
                }
            });
            for (int tour = 1; tour <= ciel; tour++)      // la matiere grossit d'un carreau a chaque tour (six voisins)
            {
                int de = tour; byte nv_ = (byte)(tour + 1); Parallel.For(1, gx - 1, po, delegate(int x) { for (int y = 1; y < gy - 1; y++) for (int w = 1, i = x * gyz + y * gz + 1; w < gz - 1; w++, i++) if (V[i] == 0 && (V[i - 1] == de || V[i + 1] == de || V[i - gz] == de || V[i + gz] == de || V[i - gyz] == de || V[i + gyz] == de)) V[i] = nv_; });
            }
            int[] file = new int[1 << 20]; long places = 0, places2 = 0; int departs = 0;
            for (int zone = 0; zone <= nb; zone++)
            {
                bool pres = zone < nb; int q = zone * 6; byte m = (byte)(pres ? 64 : 128); int nf = 0, seuil = 1 + (pres ? marge : ciel), x0 = pres ? Math.Max(0, bo[q]) : 0, y0 = pres ? Math.Max(0, bo[q + 1]) : 0, z0 = pres ? Math.Max(0, bo[q + 2]) : 0, x1 = pres ? Math.Min(gx - 1, bo[q + 3]) : gx - 1, y1 = pres ? Math.Min(gy - 1, bo[q + 4]) : gy - 1, z1 = pres ? Math.Min(gz - 1, bo[q + 5]) : gz - 1;
                if (!pres) { file[nf++] = 0; V[0] |= m; } else for (int i = 0; i < ns; i++) { int x = (int)((S[i * 3] - bx) / pas), y = (int)((S[i * 3 + 1] - by) / pas), w = (int)((S[i * 3 + 2] - bz) / pas); if (x < x0 || y < y0 || w < z0 || x > x1 || y > y1 || w > z1) continue; int j = x * gyz + y * gz + w; if (Libre(V[j], seuil)) { departs++; if ((V[j] & m) == 0) { V[j] |= m; file[nf++] = j; } } }
                while (nf > 0)
                {
                    int i = file[--nf]; if (pres) places++; else places2++; if (nf + 6 > file.Length) Array.Resize(ref file, file.Length * 2); int w = i % gz, y = i / gz % gy, x = i / gyz;
                    if (w > z0) Va(V, i - 1, m, seuil, file, ref nf); if (w < z1) Va(V, i + 1, m, seuil, file, ref nf); if (y > y0) Va(V, i - gz, m, seuil, file, ref nf); if (y < y1) Va(V, i + gz, m, seuil, file, ref nf); if (x > x0) Va(V, i - gyz, m, seuil, file, ref nf); if (x < x1) Va(V, i + gyz, m, seuil, file, ref nf);
                }
            }
            for (int zone = 0; zone < nb; zone++) { int q = zone * 6; for (int x = Math.Max(0, bo[q]); x <= Math.Min(gx - 1, bo[q + 3]); x++) for (int y = Math.Max(0, bo[q + 1]); y <= Math.Min(gy - 1, bo[q + 4]); y++) for (int w = Math.Max(0, bo[q + 2]), i = x * gyz + y * gz + w; w <= Math.Min(gz - 1, bo[q + 5]); w++, i++) if (V[i] < 64 && Libre(V[i], 1 + marge)) V[i] |= 32; }      // 32 : poche assez large pour un oeil mais fermee dans cette position (la soute, porte close) : une autre position peut l'ouvrir
            double tv = h.Elapsed.TotalSeconds; int[] G = new int[N]; bool corps = a.Length > 7; if (corps) Buffer.BlockCopy(Lit(a[7]), 0, G, 0, N * 4); int[] R = new int[N]; int[] C = new int[N]; int nc = 0, vus = 0; for (int i = 0; i < N; i++) if ((F[i] & 4) != 0) C[nc++] = i; long tot = 0;
            Parallel.For(0, (nc + 127) / 128, po, delegate(int bloc)
            {
                int[] pile = new int[256]; long cr = 0; int cv = 0;
                for (int q = bloc * 128; q < Math.Min(nc, bloc * 128 + 128); q++)
                {
                    int t = C[q], b = t * 9; float ux = P[b + 3] - P[b], uy = P[b + 4] - P[b + 1], uz = P[b + 5] - P[b + 2], vx = P[b + 6] - P[b], vy = P[b + 7] - P[b + 1], vz = P[b + 8] - P[b + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-14f) continue; nx /= l; ny /= l; nz /= l;
                    float ex, ey, ez; if (Math.Abs(nz) < .9f) { ex = ny; ey = -nx; ez = 0; } else { ex = 0; ey = nz; ez = -ny; } l = (float)Math.Sqrt(ex * ex + ey * ey + ez * ez); ex /= l; ey /= l; ez /= l; float fx = ny * ez - nz * ey, fy = nz * ex - nx * ez, fz = nx * ey - ny * ex; uint s = (uint)(t * 2654435761u) | 1u; Al(ref s); Al(ref s); bool deux = (F[t] & 1) != 0, autre = !corps; int k = 0;
                    for (int passe = 0; passe < 2 && k == 0; passe++)
                    {
                        int nr = passe == 0 ? n1 : n2;
                        for (int i = 0; i < nr; i++)
                        {
                            float r1 = Af(ref s), r2 = Af(ref s); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; } r1 = .01f + .98f * r1; r2 = .01f + .98f * r2; float co = (i + Af(ref s)) / nr, si = (float)Math.Sqrt(1 - co * co); double ph = 2 * Math.PI * Af(ref s); float x = si * (float)Math.Cos(ph), y = si * (float)Math.Sin(ph); float sg = deux && (Al(ref s) & 1) == 0 ? -1f : 1f; co *= sg;
                            float dx = ex * x + fx * y + nx * co, dy = ey * x + fy * y + ny * co, dz = ez * x + fz * y + nz * co, ox = P[b] + ux * r1 + vx * r2 + nx * sg * 3e-5f, oy = P[b + 1] + uy * r1 + vy * r2 + ny * sg * 3e-5f, oz = P[b + 2] + uz * r1 + vz * r2 + nz * sg * 3e-5f, d = 40f; cr++; int bute = Touche(ox, oy, oz, dx, dy, dz, 40f, -1, true, pile, ref d); if (bute < 0 || G[bute] != G[t]) autre = true;
                            for (float g = pas; g < d; g += pas * .8f)
                            {
                                float qx = (ox + dx * g - bx) / pas, qy = (oy + dy * g - by) / pas, qz = (oz + dz * g - bz) / pas; if (qx < 0 || qy < 0 || qz < 0 || qx >= gx || qy >= gy || qz >= gz) { k++; break; } byte ici = V[(int)qx * gyz + (int)qy * gz + (int)qz]; if (ici >= 64) { k++; break; } if ((ici & 32) != 0) autre = true;
                            }
                        }
                    }
                    R[t] = k > 0 || autre ? k : -1; if (k > 0) cv++;
                }
                Interlocked.Add(ref tot, cr); Interlocked.Add(ref vus, cv);
            });
            byte[] o = new byte[N * 4]; Buffer.BlockCopy(R, 0, o, 0, o.Length); File.WriteAllBytes(a[3], o); Console.WriteLine("{0} cibles, {1} vues d'une place possible, {2:N0} rayons ; volume {3} x {4} x {5}, {6:F2} m3 relies aux departs, {7:F1} au ciel, {8} departs libres sur {9}, {10:F0} s de volume, {11:F1} s", nc, vus, tot, gx, gy, gz, places * (double)pas * pas * pas, places2 * (double)pas * pas * pas, departs, ns, tv, h.Elapsed.TotalSeconds);
        }
        else if (a[0] == "image")
        {
            byte[] c = Lit(a[4]); float[] K = new float[10]; Buffer.BlockCopy(c, 4, K, 0, 40); string[] wh = a[5].Split('x'); int W = int.Parse(wh[0]), H = int.Parse(wh[1]); byte saute = (byte)(a.Length > 7 && a[7] == "1" ? 8 : 0); float[] O = new float[W * H * 4]; float ax = K[3], ay = K[4], az = K[5], rx = K[6], ry = K[7], rz = K[8], g = K[9], hx = ry * az - rz * ay, hy = rz * ax - rx * az, hz = rx * ay - ry * ax;
            Parallel.For(0, H, po, delegate(int y)
            {
                int[] pile = new int[256]; float dist = 0;
                for (int x = 0; x < W; x++)
                {
                    float u = ((x + .5f) / W * 2 - 1) * g * W / H, v = (1 - (y + .5f) / H * 2) * g, dx = ax + rx * u + hx * v, dy = ay + ry * u + hy * v, dz = az + rz * u + hz * v, l = 1f / (float)Math.Sqrt(dx * dx + dy * dy + dz * dz); dx *= l; dy *= l; dz *= l; int q = (y * W + x) * 4;
                    int t = Touche(K[0], K[1], K[2], dx, dy, dz, 200f, 1, true, pile, ref dist, saute); O[q] = t; if (t < 0) continue; int b = t * 9; float e1x = P[b + 3] - P[b], e1y = P[b + 4] - P[b + 1], e1z = P[b + 5] - P[b + 2], e2x = P[b + 6] - P[b], e2y = P[b + 7] - P[b + 1], e2z = P[b + 8] - P[b + 2], wx = K[0] + dx * dist - P[b], wy = K[1] + dy * dist - P[b + 1], wz = K[2] + dz * dist - P[b + 2];
                    float d00 = e1x * e1x + e1y * e1y + e1z * e1z, d01 = e1x * e2x + e1y * e2y + e1z * e2z, d11 = e2x * e2x + e2y * e2y + e2z * e2z, d20 = wx * e1x + wy * e1y + wz * e1z, d21 = wx * e2x + wy * e2y + wz * e2z, dn = d00 * d11 - d01 * d01; if (dn < 1e-24f) dn = 1e-24f; O[q + 1] = (d11 * d20 - d01 * d21) / dn; O[q + 2] = (d00 * d21 - d01 * d20) / dn; O[q + 3] = dist;
                }
            });
            byte[] o = new byte[O.Length * 4]; Buffer.BlockCopy(O, 0, o, 0, o.Length); File.WriteAllBytes(a[3], o); Console.WriteLine("image {0} x {1}, {2:F1} s", W, H, h.Elapsed.TotalSeconds);
        }
        else
        {
            // cameras : int32 n, puis n fois 10 float32 : oeil, avant, droite (unitaires, orthogonaux), tangente du demi-champ
            byte[] c = Lit(a[4]); int m = BitConverter.ToInt32(c, 0); float[] K = new float[m * 10]; Buffer.BlockCopy(c, 4, K, 0, m * 40); int W = int.Parse(a[5]); int[] V = new int[N], VT = new int[N]; int[] trou = new int[m], cible = new int[m], vide = new int[m], creux = new int[m]; long fond = 0;
            Parallel.For(0, m, po, delegate(int i)
            {
                int[] pile = new int[256]; float dist = 0; int b = i * 10; float ax = K[b + 3], ay = K[b + 4], az = K[b + 5], rx = K[b + 6], ry = K[b + 7], rz = K[b + 8], g = K[b + 9], hx = ry * az - rz * ay, hy = rz * ax - rx * az, hz = rx * ay - ry * ax; uint s = (uint)(i * 2654435761u) | 1u; Al(ref s); Al(ref s); long f = 0;
                for (int y = 0; y < W; y++) for (int x = 0; x < W; x++)
                {
                    float u = ((x + Af(ref s)) / W * 2 - 1) * g, v = ((y + Af(ref s)) / W * 2 - 1) * g, dx = ax + rx * u + hx * v, dy = ay + ry * u + hy * v, dz = az + rz * u + hz * v, l = 1f / (float)Math.Sqrt(dx * dx + dy * dy + dz * dz);
                    int t = Touche(K[b], K[b + 1], K[b + 2], dx * l, dy * l, dz * l, 60f, 1, true, pile, ref dist); if (t < 0) { f++; continue; } Interlocked.Increment(ref V[t]); if ((F[t] & 8) != 0) { trou[i]++; float d1 = dist, d2 = 0; int t2 = Touche(K[b], K[b + 1], K[b + 2], dx * l, dy * l, dz * l, 60f, 1, true, pile, ref d2, 8); if (t2 < 0) { vide[i]++; System.Threading.Interlocked.Add(ref VT[t], 4); } else if (d2 - d1 > .05f) { creux[i]++; System.Threading.Interlocked.Increment(ref VT[t]); } } if ((F[t] & 4) != 0) cible[i]++;
                }
                Interlocked.Add(ref fond, f);
            });
            byte[] o = new byte[N * 4]; Buffer.BlockCopy(V, 0, o, 0, o.Length); File.WriteAllBytes(a[3], o); o = new byte[m * 16]; Buffer.BlockCopy(trou, 0, o, 0, m * 4); Buffer.BlockCopy(cible, 0, o, m * 4, m * 4); Buffer.BlockCopy(vide, 0, o, m * 8, m * 4); Buffer.BlockCopy(creux, 0, o, m * 12, m * 4); File.WriteAllBytes(a[3] + ".cam", o); o = new byte[N * 4]; Buffer.BlockCopy(VT, 0, o, 0, o.Length); File.WriteAllBytes(a[3] + ".trou", o);
            long nt = 0, nci = 0, nv = 0, nx = 0; for (int i = 0; i < m; i++) { nt += trou[i]; nci += cible[i]; nv += vide[i]; nx += creux[i]; }
            Console.WriteLine("{0} cameras de {1} x {1}, {2:N0} pixels dont {3:N0} sur les cibles, {4:N0} sur un triangle retire (fond {5:N0}, creux {6:N0}), {7:F1} s", m, W, (long)m * W * W, nci, nt, nv, nx, h.Elapsed.TotalSeconds);
        }
    }
}
