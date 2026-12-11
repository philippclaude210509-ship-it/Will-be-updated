"""Wandelt eine .glb-Datei in eine glTF-JSON-Datei mit eingebettetem Puffer um (für die Browser-Vorschau)."""
import base64, json, struct, sys

data = open(sys.argv[1], "rb").read()
assert data[:4] == b"glTF"
off, gltf, binary = 12, None, b""
while off < len(data):
    length, kind = struct.unpack_from("<I4s", data, off)
    chunk = data[off + 8: off + 8 + length]
    if kind == b"JSON":
        gltf = json.loads(chunk)
    elif kind == b"BIN\x00":
        binary = chunk
    off += 8 + length
gltf["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(binary).decode()
gltf.pop("materials", None)
for m in gltf.get("meshes", []):
    for p in m["primitives"]:
        p.pop("material", None)
json.dump(gltf, open(sys.argv[2], "w"), separators=(",", ":"))
