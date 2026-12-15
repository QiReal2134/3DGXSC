"""Open all three GLBs in Blender 4.5 LTS, arrange and verify the editable lineup.
blender -b --factory-startup --python-exit-code 3 -P tools/blender_avatars.py -- build/avatars
blender -b build/avatars/3DGXSC-Characters.blend --python-exit-code 3 -P tools/blender_avatars.py -- build/avatars --check
"""
from pathlib import Path
import math
import sys
import bpy
from mathutils import Vector

base = Path(sys.argv[sys.argv.index("--")+1]).resolve()
target = base / "3DGXSC-Characters.blend"
characters = (
    ("uniform", "01  校服", 16, 28588, .86, 14),
    ("aoi", "02  葵", 19, 34391, .055, -8),
    ("gpt", "03  GPT v3", 24, 42170, -.86, -19),
)
names = dict(zip("Eye_L Eye_R Brow_L Brow_R Lips FaceSkin NeckSkin Jacket Badge Trousers Shoe_L Shoe_R Palm_L Palm_R HairCrown HairFringe HairLong HairSides HairPin Horn_L Horn_R Fin_L Fin_R DragonTail Backpack Ribbon".split(),
                 "左眼 右眼 左眉 右眉 嘴唇 脸与耳朵 颈部 校服外套 胸标 运动裤 左鞋 右鞋 左手 右手 后发与发顶 刘海 长发 侧发 发夹 左角 右角 左翼 右翼 尾巴 书包与肩带 蝴蝶结与飘带".split()))


def check():
    scene = bpy.context.scene
    assert scene.camera and scene.camera.type == "CAMERA"
    for key, label, count, triangles, _, _ in characters:
        group = bpy.data.collections[label]
        meshes = [obj for obj in group.objects if obj.type == "MESH"]
        assert len(meshes) == count and sum(len(o.data.polygons) for o in meshes) == triangles
        for obj in meshes:
            mesh = obj.data
            assert mesh.uv_layers and mesh.color_attributes and mesh.materials
            assert obj.parent is not None and all(p.loop_total == 3 for p in mesh.polygons)
            assert all(math.isfinite(x) for v in mesh.vertices for x in v.co)
            assert all(0 <= i < len(mesh.vertices) for loop in mesh.loops for i in (loop.vertex_index,))
            assert any(n.type in {"VERTEX_COLOR", "ATTRIBUTE"} for n in mesh.materials[0].node_tree.nodes)
        zs = [(o.matrix_world @ Vector(v)).z for o in meshes for v in o.bound_box]
        assert abs(min(zs)) < .001 and 1.65 < max(zs) < 1.9
        print("CHECK", key, count, "objects,", triangles, "triangles, height", round(max(zs), 4))
    print("PASS", bpy.app.version_string, "3 characters / 59 editable meshes, UVs, vertex colours, materials, ground contact")


def point(obj, loc, focus):
    obj.location = loc
    obj.rotation_euler = (Vector(focus) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def build():
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "3DGXSC · 角色 12.1"
    scene.unit_settings.system = "METRIC"
    for key, label, _, _, x, turn in characters:
        group = bpy.data.collections.new(label)
        scene.collection.children.link(group)
        before = set(bpy.data.objects)
        result = bpy.ops.import_scene.gltf(filepath=str(base / (key + ".glb")), merge_vertices=False)
        assert "FINISHED" in result
        for obj in set(bpy.data.objects) - before:
            for col in list(obj.users_collection):
                col.objects.unlink(obj)
            group.objects.link(obj)
            if obj.type == "EMPTY":
                obj.name = label + " · 整体"
                obj.location.x = x
                obj.rotation_euler.z = math.radians(turn)
                obj.empty_display_size = .08
            else:
                part = obj.name.partition(".")[0]
                obj.name = f"{key} · {names[part]}"
                obj.data.name = f"{key}/{part}"
                obj.data.materials[0].name = obj.name
                obj.data.color_attributes.active_color_index = 0
    studio = bpy.data.collections.new("04  摄影棚（可隐藏）")
    scene.collection.children.link(studio)
    def add(data):
        obj = bpy.data.objects.new(data.name, data)
        studio.objects.link(obj)
        return obj
    camera = add(bpy.data.cameras.new("角色合照"))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 3.38
    camera.data.clip_start = .01
    point(camera, (-.085, 6, 1.45), (-.085, 0, .887))
    scene.camera = camera
    for name, pos, power, size, tint in (
            ("柔光", (2.8, 3.5, 4.2), 340, 3.2, (1., .89, .79)),
            ("补光", (-3., 2., 2.9), 235, 3.5, (.72, .87, 1.)),
            ("轮廓光", (-.1, -1.85, 3.4), 395, 2.4, (.86, .93, 1.))):
        obj = add(bpy.data.lights.new(name, "AREA"))
        obj.data.energy, obj.data.shape, obj.data.size, obj.data.color = power, "DISK", size, tint
        point(obj, pos, (0, 0, 1.05))
    profile = [(5, -.002), (-1.32, -.002)]
    for k in range(1, 25):
        angle = k * math.pi / 48
        profile.append((-1.32 - 1.25 * math.sin(angle), 1.248 - 1.25 * math.cos(angle)))
    profile.append((-2.57, 7))
    sweep = bpy.data.meshes.new("摄影棚 · 无缝背景")
    sweep.from_pydata([(x, y, z) for y,z in profile for x in (-9, 9)], [],
                      [(k, k+2, k+3, k+1) for k in range(0, len(profile)*2-2, 2)])
    for poly in sweep.polygons:
        poly.use_smooth = True
    mat = bpy.data.materials.new("雾蓝")
    mat.use_nodes = True
    mat.diffuse_color = (.39, .51, .64, 1)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = mat.diffuse_color
    sweep.materials.append(mat)
    add(sweep)
    scene.world = bpy.data.worlds.new("柔光环境")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.68, .78, .93, 1.)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .48
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.max_bounces = 5
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1664, 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//Lineup.png"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -.2
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = "SOLID"
            space.shading.color_type = "VERTEX"
            space.shading.light = "STUDIO"
            space.shading.show_specular_highlight = False
            space.clip_start = .005
            space.region_3d.view_distance = 3.15
            space.region_3d.view_location = Vector((0, 0, .91))
            space.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
            space.region_3d.view_perspective = "CAMERA"
            space.region_3d.view_camera_zoom = 11
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = None
    bpy.context.view_layer.update()
    check()
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)


if "--check" in sys.argv:
    assert Path(bpy.data.filepath).resolve() == target
    check()
else:
    build()
