"""Setzt seitlich verrutschte Drehpunkte mittiger Teile (Kopf, Maul, Schwanz …) auf die Mittelachse X=0.
Die Geometrie bleibt an derselben Stelle; aktualisiert .glb und das eingebettete .json im Atelier."""
import base64, glob, json, os, struct, sys
import numpy as np

def lies(p):
    d = open(p, 'rb').read(); off = 12; js = None; b = b''
    while off < len(d):
        ln, typ = struct.unpack_from('<II', d, off); ch = d[off+8:off+8+ln]
        if typ == 0x4E4F534A: js = json.loads(ch)
        else: b = ch
        off += 8 + ln
    return js, bytearray(b)

def schreib(p, js, b):
    jb = json.dumps(js, separators=(',', ':')).encode(); jb += b' ' * (-len(jb) % 4)
    b = bytes(b) + b'\0' * (-len(b) % 4)
    with open(p, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(jb) + len(b)))
        f.write(struct.pack('<II', len(jb), 0x4E4F534A) + jb + struct.pack('<II', len(b), 0x004E4942) + b)

for p in sorted(glob.glob('welt*/*.glb')):
    js, b = lies(p); fix = []
    for nd in js['nodes']:
        if 'mesh' not in nd or 'children' in nd: continue
        t = nd.get('translation', [0, 0, 0])
        for prim in js['meshes'][nd['mesh']]['primitives']:
            a = js['accessors'][prim['attributes']['POSITION']]
            mitte = (a['min'][0] + a['max'][0]) / 2 + t[0]
        if abs(t[0]) > 0.3 and abs(mitte) < 0.35:
            for prim in js['meshes'][nd['mesh']]['primitives']:
                a = js['accessors'][prim['attributes']['POSITION']]; bv = js['bufferViews'][a['bufferView']]
                o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 12)
                for i in range(a['count']):
                    x = struct.unpack_from('<f', b, o + i*st)[0]; struct.pack_into('<f', b, o + i*st, x + t[0])
                a['min'][0] += t[0]; a['max'][0] += t[0]
            fix.append(f"{nd['name']} {t[0]:+.2f}"); t[0] = 0.0; nd['translation'] = t
    if fix:
        schreib(p, js, b)
        js['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(bytes(b) + b'\0' * (-len(b) % 4)).decode()
        js['buffers'][0]['byteLength'] = len(b) + (-len(b) % 4)
        json.dump(js, open('atelier/' + os.path.basename(p)[:-4] + '.json', 'w'), separators=(',', ':'))
        print(p, fix)
