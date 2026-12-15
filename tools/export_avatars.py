"""Export the three static idle meshes from avatar_check to editable glTF 2.0.
Standard library only. Retains material boundaries, UV seams, corner colours
and custom normals. No baked lighting, skeleton or game-specific shaders.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import json
import math
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
CORNER = struct.Struct("<8fII")
VEC = {1: "SCALAR", 2: "VEC2", 3: "VEC3"}
PARTS = re.findall(r'"([^"]+)"', next(
    line for line in (ROOT / "native/components/assembly.hpp").read_text("utf8").splitlines()
    if "const char* partName[]" in line))
ROUGHNESS = [float(n) for n in re.findall(r"^\{([\d.]+)f,", (
    ROOT / "native/avatar_materials.inc").read_text("utf8"), re.M)]
if len(PARTS) != 24 or len(ROUGHNESS) < 24:
    raise ValueError("Check the native avatar slot layout before exporting")


def linear(channel):
    x = channel / 255.0
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


LUT = [linear(n) for n in range(256)]


def read_mesh(path):
    data = path.read_bytes()
    if not data or len(data) % (3 * CORNER.size):
        raise ValueError(f"{path}: incomplete triangle")
    parts = defaultdict(list)
    previous = None
    extras = iter(("Badge", "Backpack", "Ribbon"))
    for index, corner in enumerate(CORNER.iter_unpack(data)):
        slot = corner[-1]
        if slot >= len(PARTS) or not all(map(math.isfinite, corner[:8])):
            raise ValueError(f"{path}: invalid corner {index}")
        if slot != previous:
            if index % 3:
                raise ValueError("Inconsistent material inside triangle")
            # The three accessory draws in Person use the same shading slot
            # in the player. Preserve their draw boundaries for the editor.
            name = next(extras) if slot == 8 and path.stem == "aoi" else PARTS[slot]
            previous = slot
        parts[slot, name].append(corner[:-1])
    if path.stem == "aoi":
        badge, bag, bow = (parts[8, n] for n in ("Badge", "Backpack", "Ribbon"))
        if not (badge and bag and bow and max(v[2] for v in badge) < 0 and
                max(v[2] for v in bag) > .2 and min(v[1] for v in bow) > 1.39):
            raise ValueError("Check the order of the three accessory draws")
    return parts


def export(src, dst):
    parts = read_mesh(src)
    binary = bytearray()
    doc = {
        "asset": {"version": "2.0", "generator": "3DGXSC 12.1 / static character export"},
        "scene": 0, "scenes": [{"name": src.stem, "nodes": [0]}],
        "nodes": [{"name": src.stem, "children": []}],
        "materials": [], "meshes": [], "bufferViews": [], "accessors": [],
    }

    def accessor(values, width, indices=False, bounds=False):
        fmt = struct.Struct("<" + str(width) + ("I" if indices else "f"))
        offset = len(binary)
        for value in values:
            binary.extend(fmt.pack(*value))
        view = {"buffer": 0, "byteOffset": offset, "byteLength": len(binary) - offset,
                "target": 34963 if indices else 34962}
        attr = {"bufferView": len(doc["bufferViews"]), "count": len(values),
                "componentType": 5125 if indices else 5126, "type": VEC[width]}
        if bounds:
            attr.update(min=list(map(min, zip(*values))), max=list(map(max, zip(*values))))
        doc["bufferViews"].append(view)
        doc["accessors"].append(attr)
        return len(doc["accessors"]) - 1

    total = 0
    for (slot, name), corners in sorted(parts.items()):
        unique = {}
        indices = [(unique.setdefault(v, len(unique)),) for v in corners]
        total += len(unique)
        attrs = {
            "POSITION": accessor([v[:3] for v in unique], 3, bounds=True),
            "NORMAL": accessor([v[3:6] for v in unique], 3),
            "TEXCOORD_0": accessor([v[6:8] for v in unique], 2),
            "COLOR_0": accessor([tuple(LUT[(v[8] >> s) & 255] for s in (16, 8, 0))
                                 for v in unique], 3),
        }
        mat = {"name": name, "doubleSided": True, "pbrMetallicRoughness": {
            "metallicFactor": .78 if slot == 18 else 0., "roughnessFactor": ROUGHNESS[slot]}}
        prim = {"attributes": attrs, "indices": accessor(indices, 1, indices=True),
                "material": len(doc["materials"])}
        doc["nodes"][0]["children"].append(len(doc["nodes"]))
        doc["nodes"].append({"name": name, "mesh": len(doc["meshes"]), "extras": {"playerSlot": slot}})
        doc["meshes"].append({"name": name, "primitives": [prim]})
        doc["materials"].append(mat)
    doc["buffers"] = [{"byteLength": len(binary)}]
    body = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode("utf8")
    body += b" " * (-len(body) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(body) + len(binary), len(body), b"JSON")
    with dst.open("xb") as out:
        out.write(header)
        out.write(body)
        out.write(struct.pack("<I4s", len(binary), b"BIN\0"))
        out.write(binary)
    print(dst, "objects", len(parts), "vertices", total, "triangles",
          sum(map(len, parts.values())) // 3, "bytes", dst.stat().st_size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mesh", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for avatar in ("uniform", "aoi", "gpt"):
        export(args.mesh / (avatar + ".bin"), args.output / (avatar + ".glb"))
