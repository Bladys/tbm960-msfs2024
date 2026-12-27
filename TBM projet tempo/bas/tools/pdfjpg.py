import sys, re, zlib, os
src, outdir, pfx = sys.argv[1], sys.argv[2], sys.argv[3]
minlen = int(sys.argv[4]) if len(sys.argv) > 4 else 8000
d = open(src, 'rb').read()
n = 0
for m in re.finditer(rb'stream\r?\n', d):
    s = m.end()
    e = d.find(b'endstream', s)
    if e < 0:
        continue
    # dictionary just before the stream
    h0 = d.rfind(b'obj', max(0, s - 3000), s)
    head = d[h0:s] if h0 > 0 else d[max(0, s-800):s]
    raw = d[s:e]
    if b'DCTDecode' in head or raw[:3] == b'\xff\xd8\xff':
        data = raw
        if b'FlateDecode' in head and raw[:3] != b'\xff\xd8\xff':
            try:
                data = zlib.decompress(raw)
            except Exception:
                try:
                    data = zlib.decompressobj().decompress(raw)
                except Exception:
                    continue
        if data[:2] == b'\xff\xd8' and len(data) >= minlen:
            fn = os.path.join(outdir, '%s_%03d.jpg' % (pfx, n))
            open(fn, 'wb').write(data)
            w = re.search(rb'/Width\s+(\d+)', head)
            hh = re.search(rb'/Height\s+(\d+)', head)
            print(n, os.path.basename(fn), len(data), w and w.group(1).decode(), hh and hh.group(1).decode())
            n += 1
print('total', n)
