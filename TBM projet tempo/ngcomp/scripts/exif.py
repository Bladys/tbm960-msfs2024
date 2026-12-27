import sys, struct
for p in sys.argv[1:]:
    d=open(p,'rb').read(); i=d.find(b'Exif\0\0')
    print(p.split('/')[-1])
    if i<0: print('  no EXIF'); continue
    t=d[i+6:]; e='<' if t[:2]==b'II' else '>'
    def u16(o): return struct.unpack(e+'H',t[o:o+2])[0]
    def u32(o): return struct.unpack(e+'I',t[o:o+4])[0]
    sz={1:1,2:1,3:2,4:4,5:8,7:1,9:4,10:8}
    want={0x010F:'make',0x0110:'model',0x0112:'orientation',0x0131:'software',0x829A:'exposure',0x829D:'fnumber',0x920A:'focal',0xA405:'focal35',0xA002:'width',0xA003:'height',0xA434:'lens',0x9003:'date',0xA20E:'fpxres',0xA210:'fpunit'}
    def walk(o,depth=0):
        for k in range(u16(o)):
            q=o+2+12*k; tag,ty,n=u16(q),u16(q+2),u32(q+4)
            ln=sz.get(ty,1)*n; off=q+8 if ln<=4 else u32(q+8)
            if tag==0x8769: walk(u32(q+8),depth+1); continue
            if tag in want:
                if ty==2: v=t[off:off+n].split(b'\0')[0].decode('latin1')
                elif ty==3: v=u16(off)
                elif ty==4: v=u32(off)
                elif ty in(5,10): b=u32(off+4); v=round(u32(off)/b,5) if b else None
                else: v='?'
                print('  ',want[tag],v)
    try: walk(u32(4))
    except Exception as x: print('  stop',x)
