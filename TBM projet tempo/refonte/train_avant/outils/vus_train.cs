// Rayons : qui voit quoi ? Petit lanceur de rayons, sans carte graphique, a basse priorite. csc /o+ /platform:x64 rayons.cs   (C# 5, compilateur livre avec Windows)
//   rayons fuite <tri> <drapeaux> <sortie> <n1> <n2> <fils>            pour chaque triangle cible : combien de rayons partis de sa face atteignent l'exterieur (n1 essais, puis n2 de plus s'il n'y en a aucun)
//   rayons vues  <tri> <drapeaux> <sortie> <cameras> <cote> <fils>     pour chaque camera : quel triangle voit chaque pixel ; nombre de pixels par triangle ; derriere un triangle retire : rien (trou), ou une autre piece a plus de 5 cm (creux)
//   rayons image <tri> <drapeaux> <sortie> <camera> <large>x<haut> <fils> [1 : sans les triangles retires]     une image : par pixel, triangle, position dans le triangle, distance
// tri : int32 n, puis n fois 9 float32. drapeaux : 1 octet par triangle : 1 deux faces, 2 n'arrete pas la vue, 4 cible, 8 retire (vues : compte a part). Une face vue de dos est transparente, comme dans le jeu.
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
    static uint Al(ref uint s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
    static float Af(ref uint s) { return (Al(ref s) >> 8) * (1f / 16777216f); }
    static void Main(string[] a)
    {
        Process.GetCurrentProcess().PriorityClass = ProcessPriorityClass.Normal; Stopwatch h = Stopwatch.StartNew(); byte[] z = Lit(a[1]); N = BitConverter.ToInt32(z, 0); P = new float[N * 9]; Buffer.BlockCopy(z, 4, P, 0, N * 36); z = null; F = Lit(a[2]); if (F.Length != N) throw new Exception("drapeaux"); Arbre(); GC.Collect(); Console.WriteLine("{0} triangles, {1} noeuds, {2:F1} s", N, nn, h.Elapsed.TotalSeconds);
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
        else if (a[0] == "vus")
        {
            // vus <tri> <drapeaux> <sortie> <n1> <n2> <fils> <points> : pour chaque triangle cible, est-il vu ? 1 : un rayon au hasard parti de sa face sort de l'avion ; 2 : vu d'un des points donnes (dans la cabine, les embrasures) ; 0 : jamais
            // points : int32 m, puis m fois 3 float32
            int n1 = int.Parse(a[4]), n2 = int.Parse(a[5]); byte[] c0 = Lit(a[7]); int m = BitConverter.ToInt32(c0, 0); float[] K = new float[m * 3]; Buffer.BlockCopy(c0, 4, K, 0, m * 12); byte[] R = new byte[N]; int[] C = new int[N]; int nc = 0; for (int i = 0; i < N; i++) if ((F[i] & 4) != 0) C[nc++] = i; long tot = 0;
            Parallel.For(0, (nc + 255) / 256, po, delegate(int bloc)
            {
                int[] pile = new int[256]; long c = 0; float dist = 0; int dernier = 0;
                for (int q = bloc * 256; q < Math.Min(nc, bloc * 256 + 256); q++)
                {
                    int t = C[q], b = t * 9; float ux = P[b + 3] - P[b], uy = P[b + 4] - P[b + 1], uz = P[b + 5] - P[b + 2], vx = P[b + 6] - P[b], vy = P[b + 7] - P[b + 1], vz = P[b + 8] - P[b + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-14f) continue; nx /= l; ny /= l; nz /= l;
                    float ex, ey, ez; if (Math.Abs(nz) < .9f) { ex = ny; ey = -nx; ez = 0; } else { ex = 0; ey = nz; ez = -ny; } l = (float)Math.Sqrt(ex * ex + ey * ey + ez * ez); ex /= l; ey /= l; ez /= l; float fx = ny * ez - nz * ey, fy = nz * ex - nx * ez, fz = nx * ey - ny * ex; uint s = (uint)(t * 2654435761u) | 1u; Al(ref s); Al(ref s); bool vu = false;
                    for (int passe = 0; passe < 3 && !vu; passe++)
                    {
                        if (passe == 1 && n1 == 0) continue; if (passe == 1)                                                                                 // les points de vue, a partir du dernier qui a servi : les triangles voisins sont vus du meme endroit
                        {
                            for (int e = 0; e < 4 && !vu; e++)
                            {
                                float r1 = e == 0 ? 1f / 3 : e == 1 ? .06f : e == 2 ? .88f : .06f, r2 = e == 0 ? 1f / 3 : e == 1 ? .06f : e == 2 ? .06f : .88f, ox = P[b] + ux * r1 + vx * r2 + nx * 3e-5f, oy = P[b + 1] + uy * r1 + vy * r2 + ny * 3e-5f, oz = P[b + 2] + uz * r1 + vz * r2 + nz * 3e-5f;
                                for (int j = 0; j < m; j++)
                                {
                                    int k = (dernier + j) % m; float dx = K[k * 3] - ox, dy = K[k * 3 + 1] - oy, dz = K[k * 3 + 2] - oz, d = (float)Math.Sqrt(dx * dx + dy * dy + dz * dz); if (d < 1e-4f) continue; dx /= d; dy /= d; dz /= d; if (dx * nx + dy * ny + dz * nz < .01f) continue; c++;
                                    if (Touche(ox, oy, oz, dx, dy, dz, d, -1, false, pile, ref dist) < 0) { vu = true; R[t] = 2; dernier = k; break; }
                                }
                            }
                            continue;
                        }
                        int nr = passe == 0 ? n1 : n2;
                        for (int i = 0; i < nr; i++)
                        {
                            float r1 = Af(ref s), r2 = Af(ref s); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; } r1 = .01f + .98f * r1; r2 = .01f + .98f * r2; float co = (i + Af(ref s)) / nr, si = (float)Math.Sqrt(1 - co * co); double ph = 2 * Math.PI * Af(ref s); float x = si * (float)Math.Cos(ph), y = si * (float)Math.Sin(ph);
                            float dx = ex * x + fx * y + nx * co, dy = ey * x + fy * y + ny * co, dz = ez * x + fz * y + nz * co, ox = P[b] + ux * r1 + vx * r2 + nx * 3e-5f, oy = P[b + 1] + uy * r1 + vy * r2 + ny * 3e-5f, oz = P[b + 2] + uz * r1 + vz * r2 + nz * 3e-5f; c++;
                            if (Touche(ox, oy, oz, dx, dy, dz, 30f, -1, false, pile, ref dist) < 0) { vu = true; R[t] = 1; break; }
                        }
                    }
                }
                Interlocked.Add(ref tot, c);
            });
            File.WriteAllBytes(a[3], R); int[] n_ = new int[3]; for (int i = 0; i < nc; i++) n_[R[C[i]]]++; Console.WriteLine("{0} cibles : {1} vues de dehors, {2} vues d'un point, {3} jamais ; {4:N0} rayons, {5:F1} s", nc, n_[1], n_[2], n_[0], tot, h.Elapsed.TotalSeconds);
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
