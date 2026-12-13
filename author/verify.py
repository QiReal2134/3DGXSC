"""Cross-check the exported GXR, JSON layouts and packed Blender model."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy


ROOT = Path(__file__).resolve().parent
REFERENCE_GXR = "9d9d6131e8aeb2e319fc37a3456451a2b843e63f2faacceb9674822e54c94c0a"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_geometry(folder, textures, strict):
    geometry = folder / "campus.gxr"
    stats = read_json(folder / "campus.stats.json")
    materials = read_json(folder / "campus.mat.json")
    header = struct.Struct("<5I96s40s36s36s10f")
    used = set()
    seen = set()
    total = 0
    with geometry.open("rb") as stream:
        magic, count = struct.unpack("<4sI", stream.read(8))
        require(magic == b"GXR7" and count == len(stats), "Bad geometry header or batch count")
        for _ in range(count):
            batch = header.unpack(stream.read(header.size))
            room, flags, vertices, faces, triangles = batch[:5]
            name, material, base, normal = [s.partition(b"\0")[0].decode() for s in batch[5:9]]
            require(name not in seen, f"Duplicate batch: {name}")
            seen.add(name)
            values = tuple(stats[name][key] for key in ("room", "flags", "vertices", "faces", "triangles", "material"))
            require(values == (*batch[:5], material), f"GXR/statistics mismatch: {name}")
            maps = materials[material]["maps"]
            require((base, normal) == (maps.get("base", ""), maps.get("normal", "")), f"Map mismatch: {name}")
            used.update(tex for tex in (base, normal) if tex)
            # Per loop: position + normal + UV. Per face: loop count + normal.
            stream.seek(32 * vertices + 16 * faces + 12 * triangles, 1)
            total += triangles
        require(stream.tell() == geometry.stat().st_size, "Geometry is truncated or has trailing bytes")
    require(used == set(textures) and len(used) == 45, "The 45 referenced surface maps must be present")
    sha = digest(geometry)
    print(f"GXR: {count} batches, {total} triangles, SHA256 {sha}", flush=True)
    if strict:
        require(sha == REFERENCE_GXR, "Geometry differs from the reference build")


def verify_layouts(folder):
    classes = read_json(folder / "classroom-instances.json")
    numbers = {201, 202, 203, 204, 301, 302, 303, 304}
    require({classes["sourceRoom"], *classes["copyRooms"]} == numbers, "Missing classroom")
    require(len(classes["copies"]) == len(classes["copyRooms"]) == 7, "Expected seven linked copies")
    require({room["number"] for room in classes["rooms"]} == numbers, "Incomplete classroom poses")
    dining = read_json(folder / "dining-layout.json")
    require(dining["one"]["front"][:2] != dining["two"]["front"][:2], "Dining entrances overlap")
    pairs = read_json(folder / "washrooms-layout.json")["pairs"]
    require(len(pairs) == len({pair["id"] for pair in pairs}) == 16, "Expected 16 washroom pairs")
    expected = {"opposed": "female", "parallel": "male"}
    require({pair["layout"] for pair in pairs} == set(expected), "Missing a washroom layout")
    for pair in pairs:
        require(pair["window"]["sex"] == pair["windowSex"] == expected[pair["layout"]], pair["id"])
        require({room["id"] for room in pair["rooms"]} == {"F", "M"}, pair["id"])
    print("Layouts: 8 classrooms, 2 dining entrances and 16 washroom pairs", flush=True)
    return classes


def verify_scene(folder, textures, classes):
    project = folder / "campus-8.blend"
    if not bpy.data.filepath or Path(bpy.data.filepath).resolve() != project:
        bpy.ops.wm.open_mainfile(filepath=str(project), load_ui=False, use_scripts=False)
    require(len(bpy.data.scenes) == 1 and not bpy.data.libraries, "Expected one self-contained scene")
    blobs = {}
    for image in bpy.data.images:
        if image.source == "FILE":
            require(image.packed_file is not None, f"Unpacked map: {image.name}")
            filename = Path(image.filepath.removeprefix("//")).name
            blobs[filename] = hashlib.sha256(image.packed_file.data).hexdigest()
    require(blobs == textures, "Packed maps differ from textures/")
    scene = bpy.context.scene
    objects = list(scene.objects)
    meshes = [obj for obj in objects if obj.type == "MESH"]
    fittings = Counter(obj.active_material.name for obj in meshes if obj.name.startswith("WR8") and obj.active_material)
    require(fittings["wrMirror"] == 32 and fittings["wrFrost"] == 16, "Mirror/window count changed")
    prefix = classes["templatePrefix"]
    source = {obj.data.as_pointer(): obj for obj in meshes if obj.name.startswith(prefix) and not obj.name.startswith(prefix + ".")}
    require(bool(source) and scene.get("GXSC_CL8_CLASS_COUNT") == 8, "Missing classroom template")
    for number, pose in zip(classes["copyRooms"], classes["copies"]):
        copies = [obj for obj in meshes if obj.name.startswith(f"{prefix}.{number:03d} ")]
        require(len(copies) == len(source) and {obj.data.as_pointer() for obj in copies} == set(source),
                f"Room {number} does not share the template meshes")
        delta = [a - b for a, b in zip(pose[:3], classes["source"][:3])]
        delta[1] *= -1  # The layout stores [x, z, height], Blender uses [x, -z, height].
        for obj in copies:
            base = source[obj.data.as_pointer()]
            actual = obj.matrix_world.translation - base.matrix_world.translation
            require(max(abs(a - b) for a, b in zip(actual, delta)) < 0.0005, f"Misplaced mesh: {obj.name}")
    print("Blender:", dict(Counter(obj.type for obj in objects)), f"{len(blobs)} packed maps", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build")
    parser.add_argument("--raw-only", action="store_true", help="Skip the editable Blender file")
    parser.add_argument("--strict", action="store_true", help="Require the reference GXR digest")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    folder = args.output.expanduser().resolve()
    textures = {p.name: digest(p) for p in (ROOT / "textures").iterdir() if p.suffix.lower() in (".jpg", ".png")}
    verify_geometry(folder, textures, args.strict)
    classes = verify_layouts(folder)
    if not args.raw_only:
        verify_scene(folder, textures, classes)
    print("3DGXSC model checks passed", flush=True)


if __name__ == "__main__":
    main()
