"""Blender 4.5 LTS: editable geometry and matched inspection cameras from v13.
Run inside Blender, not system Python. See README.md. No video frames are used.
A Blender unit is a metre. World (x,y,z) in GXP maps to Blender (x,-z,y).
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile
import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prepare_scene import blocks, xpress, parse, file_sha, require

QA = HERE / 'qa'
EXTRA = ('perimeter13','niche13','east13','film13')
PROVENANCE = '02  位置依据.json'
CAM_INDEX = '01  核对机位.txt'
AREA_INDEX = '03  分区与依据.txt'
# These are subject links, not per-mesh measurements. A collection can include
# fitted or background parts and an observed view can span multiple collections.
AREA_CUES = {
    1:'C01 C02 C04', 2:'R04 R05 R06 R07 R08 G01 G03 G13',
    3:'R01 R02 R03 R04 T04 T05 B08 G11', 4:'T01 T02 T03 X01',
    5:'T03 T01 T02', 6:'T01 T04 T05 T06 T10 T11 T13 T14 G10 X01',
    7:'T07 G08 G10 B01 B03', 8:'B01 B02 B03 G05',
    9:'B04 B05 B06 B07 B08 G09 G15', 10:'T08 T09 G08',
    11:'G02 B07 T12', 12:'C03 C04 G03 G04 G06 G07 R09 G15',
    13:'C04 X02', 14:'C04', 16:'G01 G02 G11', 17:'G03 G08 G13 R08',
    18:'G04 G12 G14', 19:'G05 G06 G07 G14 B02 R09', 20:'G09 G10 G15 T14'
}
BASE_CUES = {
    'bo-gardenup':'C01', 'bo-airmap':'C02', 'sp-dgate':'R04', 'ac-desk':'T02',
    'ac-hall':'T01', 'ac-exit':'T04', 'sp-cback':'T04', 'sp-bentry':'T05',
    'lone':'T05', 'bair2':'T05', 'b4':'B08', 'sp-balley':'B08',
    'first':'T06', 'ac-smaindoor':'T06', 'at-air':'T07', 'at-garden':'T07',
    'at-table':'B01', 'at-court':'B01', 'at-west':'B02', 'asc1':'B04',
    'arc_walk':'G09', 'arc_bridge':'B06', 'arc_blue':'B07',
    'ent-lobby':'T08', 'ent-piano':'T09', 'ent-upstairs':'T09'
}
NEW = {'13C':16,'13N':17,'13S':18,'13W':19}
COPY = {'201':(-17.5,0,-44.5), '202':(-6.2,0,-44.5), '204':(11.3,0,0),
        '301':(-17.5,4,-44.5), '302':(-6.2,4,-44.5), '303':(0,4,0), '304':(11.3,4,0)}
SECTIONS = [
    '01  博慧楼与花园弧梯', '02  体育馆与环廊', '03  操场、场门与步桥',
    '04  教室 203 · 共享原型', '05  教室 · 七个实例', '06  教学楼与楼梯',
    '07  下沉中庭与大阶', '08  风雨操场与乒乓球廊', '09  游泳馆与展廊',
    '10  博知楼门厅', '11  食堂与图书馆', '12  校门、道路与绿化',
    '13  校园标识及附属', '14  校外街区', '15  核对相机与日光',
    '16  13C · 馆场横街与餐厅界面', '17  13N · 北路、凹廊与外梯',
    '18  13S · 西侧内街与跨路雨棚', '19  13W · 西口与南西外环',
    '20  校道展廊与南翼门内', '21  地点相机 · 站号索引'
]
def section(b):
    p=b.name.split()[0]
    if p=='CL8H':return 4
    if p in NEW:return NEW[p]
    if '· 13 ' in b.name and p in ('GD8C','SC8-S-1F'):return 20
    if p in ('09a','29','BO') or '博慧楼' in b.name:return 1
    if p.startswith(('GX8','GY8','07','08','体育馆')):return 2
    if p in ('03','04','05','06','09','24','24b','25','26') or p.startswith(('操场','二层操场')):return 3
    if p.startswith(('SX8','SC8','WR8','CL8S','东梯','西梯','北教学楼','南教学楼','南楼','北楼','中庭楼','中庭回廊')) or p in ('10','11','12','13','14','15'):return 6
    if p.startswith(('AT8','下沉中庭','中庭','西庭')):return 7
    if p in ('BH8','BS8'):return 8
    if p.startswith(('GD8','PL8','BA8')):return 9
    if p in ('27','LO8') or '博知楼' in b.name:return 10
    if p.startswith(('DN8','LIB8','图书馆','食堂')) or p=='31':return 11
    if p.startswith(('01','02','16','18','21','花园','树冠','校门')):return 12
    if p=='ENV' or b.flags&2048:return 14
    return 13

def vec(p):
    x,y,z=p
    return Vector((x,-z,y))

def xyz(a):
    q=np.ascontiguousarray(a[:,[0,2,1]])
    q[:,1]*=-1
    return q

def trim(name,limit=60):
    return name.encode('utf8')[:limit].decode('utf8','ignore').rstrip()

def image_id(b):
    return b.header[7].split(b'\0')[0].decode('ascii')

def load_data(path,expected):
    table={}
    raw=None
    for key,buf,n in blocks(path):
        if key=='campus.mesh':
            raw=xpress(buf,n)
        elif (key.endswith('.png') or key.endswith('.jpg')) and not key.endswith('_n.jpg'):
            require(not n and key==Path(key).name, 'unexpected image block')
            table[key]=buf
    require(raw and hashlib.sha256(raw).hexdigest()==expected, 'mesh differs from build digest')
    groups=parse(raw)
    require({'13N','13W','13C'} <= {b.name.split()[0] for b in groups},
            'expected a v13 perimeter package, not the v12 baseline')
    return groups,table

def textures(groups,table):
    result={}
    with tempfile.TemporaryDirectory() as tmp:
        for key in sorted(set(image_id(b) for b in groups)-{''}):
            path=Path(tmp)/key
            path.write_bytes(table[key])
            im=bpy.data.images.load(str(path),check_existing=False)
            require(min(im.size)>0 and im.has_data, 'failed to load '+key)
            im.pack()
            im.filepath_raw='//GXP/'+key
            result[key]=im
    return result

def create_material(b,materials,images):
    h=b.header
    key=(b.material,image_id(b),b.flags&123,*h[9:])
    if key in materials:return materials[key]
    mat=bpy.data.materials.new(b.material)
    mat['GXP material']=b.material
    r,g,bl,rough,metal,alpha,cutoff,emission,spec,normal=h[9:]
    rgb=(r,g,bl,1.)
    if b.flags&8:alpha=min(alpha,.39)
    if b.flags&32:alpha=min(alpha,.73)
    mat.diffuse_color=(r,g,bl,alpha)
    mat.roughness=rough
    mat.metallic=metal
    mat.use_nodes=True
    tree=mat.node_tree
    p=tree.nodes.get('Principled BSDF')
    p.location=(0,210)
    p.inputs['Base Color'].default_value=rgb
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    p.inputs['Alpha'].default_value=alpha
    if emission>0:
        p.inputs['Emission Color'].default_value=rgb
        p.inputs['Emission Strength'].default_value=min(emission,4.)
    if image_id(b):
        im=tree.nodes.new('ShaderNodeTexImage')
        im.image=images[image_id(b)]
        im.location=(-710,210)
        mul=tree.nodes.new('ShaderNodeMixRGB')
        mul.location=(-310,215)
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1.
        mul.inputs[1].default_value=rgb
        tree.links.new(im.outputs['Color'],mul.inputs[2])
        tree.links.new(mul.outputs['Color'],p.inputs['Base Color'])
        if b.flags&3 or cutoff>0:
            tree.links.new(im.outputs['Alpha'],p.inputs['Alpha'])
        tree.nodes.active=im
    materials[key]=mat
    return mat

def create_mesh(i,b,mat,col):
    data=bpy.data.meshes.new(trim('%04d · %s'%(i,b.material)))
    co=xyz(b.v[:,:3])
    mi,ma=co.min(axis=0),co.max(axis=0)
    center=(mi+ma)*.5
    co-=center
    fid=b.t.reshape(-1).astype(np.int32,copy=False)
    data.vertices.add(len(co))
    data.vertices.foreach_set('co',co.ravel())
    data.loops.add(len(fid))
    data.loops.foreach_set('vertex_index',fid)
    data.polygons.add(len(b.t))
    data.polygons.foreach_set('loop_start',np.arange(0,len(fid),3,dtype=np.int32))
    data.update(calc_edges=True)
    # Keep source vertex indexing, both UV channels and the original smooth
    # normals. The GPU texture origin is upper left; Blender's is lower left.
    for name,start in (('Surface',6),('Indirect',8)):
        uv=np.ascontiguousarray(b.v[fid,start:start+2])
        uv[:,1]=1.-uv[:,1]
        data.uv_layers.new(name=name,do_init=False).data.foreach_set('uv',uv.ravel())
    data.uv_layers.active_index=0
    data.uv_layers[0].active_render=True
    data.polygons.foreach_set('use_smooth',np.ones(len(b.t),dtype=bool))
    data.normals_split_custom_set_from_vertices(xyz(b.v[:,3:6]).tolist())
    data.materials.append(mat)
    obj=bpy.data.objects.new(trim('%04d · %s · %s'%(i,b.material,b.name)),data)
    col.objects.link(obj)
    obj.location=center
    obj['GXP index']=i
    obj['GXP name']=b.name
    obj['GXP flags']=int(b.flags)
    obj['GXP material']=b.material
    obj['Collision']=bool(b.flags&8192)
    return obj,mi,ma

def qa_point(cod,t):
    # Local camera points are in the field (1) or gym (2) frame. The GXP
    # mesh and ledger station XYZ are ALREADY in world space, never rotate twice.
    x,y,z=map(float,t)
    if cod:
        require(cod in (1,2),'expected local frame')
        a=.36
        x0,z0=(-29.,25.) if cod==1 else (-38.,-54.2)
        x,z=x0+x*math.cos(a)+z*math.sin(a),z0+z*math.cos(a)-x*math.sin(a)
    return vec((x,y,z))

def route_key(slug):
    key=slug.split('-')[0]
    return {'cross':'G01','north':'G03','inner':'G04','west':'G05','outer':'G06',
            'teach':'T01','niche':'G08','east':'G09','south':'T14',
            'blue':'G13','alley':'G14','canopy':'G04','grass':'G04',
            'brace':'G11','window':'G02','plaza':'G15','bridge':'G15',
            'well':'G05'}.get(key,'')

def cue_id(slug):
    if slug in ('cross-window','cross-door'):return 'G02'
    if slug=='cross-brace':return 'G11'
    if slug in ('north-niche','north-gap'):return 'G08'
    if slug in ('north-stair','north-landing','north-flight'):return 'G13'
    if slug=='inner-ramp':return 'G12'
    if slug=='outer-well':return 'G05'
    if slug in ('west-aerial','outer-south','south-road'):return 'G07'
    if slug in ('east-class','east-door-pair','east-hall'):return 'T01'
    if slug=='south-passage':return 'G10'
    return route_key(slug)

def cameras(ledger):
    yield '全校鸟瞰', 'campus', vec((148,203,194)), vec((-2,2,-2)), 278., ''
    yield '校园平面', 'plan', vec((-3,243,-3.99)), vec((-3,0,-4)), 325., ''
    claims={r['id']:r for r in ledger.get('claims',[])}
    for q in json.loads((HERE/'qa/review12.json').read_text('utf8')):
        src=(HERE/'qa'/(q['series']+'.txt')).read_text('utf8').splitlines()
        row,=[line.split() for line in src if line.startswith(q['id']+' ')]
        cod=int(row[1])
        key=BASE_CUES[q['id']]
        require(not claims or key in claims,'unknown base cue: '+key)
        yield q['title'],q['id'],qa_point(cod,row[2:5]),qa_point(cod,row[5:]),None,key+' · '+q['source']
    for series in EXTRA:
        for line in (QA/(series+'.txt')).read_text('utf-8-sig').splitlines():
            row=line.split('#')[0].split()
            if not row:continue
            require(len(row)==8,'invalid camera line: '+line)
            slug=row[0];cod=int(row[1]);key=cue_id(slug)
            require(key and (not claims or key in claims),'unknown camera cue: '+slug+' '+key)
            desc=claims.get(key,{})
            title=desc.get('title','位置核对')
            ref=key+' · '+title+' · '+series+'.txt'
            yield slug+' · '+title,slug,qa_point(cod,row[2:5]),qa_point(cod,row[5:]),None,ref
    for s in ledger.get('stations',[]):
        # locomotion.hpp: first person at rest, no movement-induced bob.
        require(s['claims'] and all(k in claims for k in s['claims']),'unknown station cue: '+s['label'])
        x,y,z=s['x'],s['y']+1.59,s['z']
        a,t=s['yaw'],s['tilt']
        dx,dz=-math.sin(a),-math.cos(a)
        require(np.allclose([dx,dz],s['forwardXZ'],atol=2e-5),'station yaw: '+s['label'])
        eye=vec((x,y,z));aim=eye+vec((dx*math.cos(t),-math.sin(t),dz*math.cos(t)))*5.
        yield s['label']+' · '+s['name'],s['label'],eye,aim,None,' / '.join(s['claims'])+' · '+s['level']

def area_index(ledger):
    claims={r['id']:r for r in ledger['claims']}
    text=['分区 → 位置依据  |  可从此处查到相关证据编号，再到「02  位置依据.json」查看原片、帧号与限制。',
          '这里按空间主题交叉索引。每组包含拟合及示意部件，不代表组内每件物体都能在画面中逐一辨认。',
          '分区 15 和 21 是机位，逐帧对应记录在「01  核对机位.txt」中。','']
    for k,keys in AREA_CUES.items():
        text.append(SECTIONS[k-1])
        for key in keys.split():
            r=claims[key]
            text.append('    %s  %s  [%s]'%(key,r['title'],r['level']))
        text.append('')
    return '\n'.join(text)+'\n'

def camera_set(scene,columns,ledger):
    col=columns[15]
    ids={s['label'] for s in ledger.get('stations',[])}
    index=['帧号    机位 ID    视图    对照依据','以下均为模型核对视角，不是视频相机的测量姿态。','']
    seen=set()
    for number,(title,slug,eye,aim,wide,ref) in enumerate(cameras(ledger),1):
        require(slug not in seen,'duplicate camera ID: '+slug)
        seen.add(slug)
        index.append('%03d    %s    %s    %s'%(number,slug,title,ref))
        label=trim('%03d  %s'%(number,title))
        cam=bpy.data.cameras.new(label)
        obj=bpy.data.objects.new(label,cam)
        (columns[21] if slug in ids else col).objects.link(obj)
        obj['Camera ID']=slug
        obj['Film cue']=ref
        obj['Eye W XYZ']=[eye.x,eye.z,-eye.y]
        obj['Aim W XYZ']=[aim.x,aim.z,-aim.y]
        obj.location=eye
        obj.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler()
        cam.clip_start=.035 if not wide else .2
        cam.clip_end=1200.
        cam.display_size=.45
        if wide:
            cam.type='ORTHO'
            cam.ortho_scale=wide
        else:
            cam.sensor_fit='VERTICAL'
            cam.sensor_height=24.
            cam.lens=12./math.tan(math.radians(61.)/2)
        key=scene.timeline_markers.new(label,frame=number)
        key.camera=obj
        if number==1:scene.camera=obj
    scene.frame_start=1
    scene.frame_end=number
    scene.frame_set(1)
    doc=bpy.data.texts.new(CAM_INDEX)
    doc.write('\n'.join(index)+'\n')
    doc.cursor_set(0)
    lamp=bpy.data.lights.new('日光 · 材质预览',type='SUN')
    lamp.energy=2.2
    lamp.angle=math.radians(7.)
    sun=bpy.data.objects.new(lamp.name,lamp)
    col.objects.link(sun)
    sun.rotation_euler=Vector((.62,.67,-1.28)).to_track_quat('-Z','Y').to_euler()
    sun.location=(-42,-65,96)
    sun.hide_select=True

def setup_view(scene):
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1.
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.fps=1
    scene.display.render_aa='8'
    scene.world=bpy.data.worlds.new('晴空')
    scene.world.color=(.78,.84,.92)
    scene.view_settings.view_transform='Standard'
    scene.display.light_direction=(.46,-.54,.72)
    scene.view_settings.exposure=.34
    scene.display.shadow_focus=.78
    def shade(s):
        s.color_type='MATERIAL'
        s.light='STUDIO'
        s.studio_light='paint.sl'
        s.show_cavity=True
        s.cavity_type='BOTH'
        s.cavity_ridge_factor=.53
        s.cavity_valley_factor=1.08
        s.curvature_ridge_factor=.38
        s.curvature_valley_factor=.75
        s.show_shadows=True
        s.shadow_intensity=.29
        s.show_specular_highlight=False
        s.background_type='WORLD'
    shade(scene.display.shading)
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.clip_start=.035
                space.clip_end=1400.
                space.shading.type='SOLID'
                shade(space.shading)
                space.region_3d.view_distance=170
                space.region_3d.view_location=Vector((-2,2,2))
                space.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=6
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath='//views/v13_'

HELP="""高新三初 · v13  |  位置核对工作版
以发行包 Campus.gxp 为准。1 单位 = 1 米；影像重建，不是实测。

第 1 帧为鸟瞰，第 2 帧为平面；第 3–28 帧保留原 26 个视角，后续为本轮复查和地点机位。
用文本编辑器打开「01  核对机位.txt」按编号、依据代码或名称查找视角，在时间轴输入帧号。
分区 16–20 是本轮新增组件；与旧结构相接的局部改动仍在原分区里。
有「02  位置依据.json」时，可按代码查阅原片帧号、画面看得见的内容、推断和限制。
「03  分区与依据.txt」按大纲分区列出相关条目；分区内每个零件并非都由实拍直接确定。
地点机位按世界脚点抬高 1.59 米；专用复查机位记录的是眼点，不再叠加身高。
左右方向键每次切换一帧；数字键盘 0 切换相机与自由视角；Home 查看全部。
界面默认隐藏辅助线。用右上角叠加层按钮可切换辅助显示。
选中某件后按数字键盘小数点聚焦，斜杠隔离。用大纲视图分区隐藏屋顶和楼板看内部。
选择同组零件时，可在大纲视图对组空物体使用“选择层级”；移动父对象会带动所有子件。
203 是 8 间同构教室的原型。201、202、204 及 301–304 是集合实例。
改 203 会同步影响另外 7 间；单独改某间前，请先对该实例使用“使实例独立化”。
网格对象的自定义属性保留 GXP index、GXP name、材质和碰撞标志，载入脚本位于源码 tools/。
Surface / Indirect 两套 UV 的 V 轴按 Blender 约定转换。原游戏 XYZ → Blender (X, -Z, Y)。

本文件侧重几何编辑。使用简化材质和内嵌底色贴图，默认工作台为实色；树叶、围网和
玻璃的透明度请在材质预览中查看。游戏的动态人物、天气、间接光照及实时材质不在此文件中。
直接改 .blend 不会回写 .gxp；发布场景请修改 tools/photos12 中对应的源参数，重新构建并检验。
"""
def build(path,dest,expected,ledger):
    require(not dest.exists() and dest.suffix=='.blend','choose a new .blend path')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='高新三初 · v13'
    scene['Campus.gxp SHA256']=file_sha(path)
    scene['campus.mesh SHA256']=expected
    scene['Coordinates']='GXP (X,Y,Z) to Blender (X,-Z,Y), metre'
    groups,table=load_data(path,expected)
    images=textures(groups,table)
    print('GXP',len(groups),'draw groups;',len(images),'packed base maps',flush=True)
    columns={}
    for k,title in enumerate(SECTIONS,1):
        col=bpy.data.collections.new(title)
        scene.collection.children.link(col)
        col.color_tag='COLOR_%02d'%([4,4,4,5,5,5,3,3,3,2,2,6,6,8,1,4,4,6,6,5,1][k-1])
        columns[k]=col
    parents={}
    materials={}
    for i,b in enumerate(groups):
        k=section(b)
        name=b.name.rsplit(' · ',1)[0]
        col=columns[k]
        obj,mi,ma=create_mesh(i,b,create_material(b,materials,images),col)
        parents.setdefault((k,name),[]).append((obj,mi,ma))
        if (i+1)%500==0:print(i+1,'/',len(groups),flush=True)
    for j,((k,name),parts) in enumerate(parents.items()):
        center=(np.min([t[1] for t in parts],axis=0)+np.max([t[2] for t in parts],axis=0))*.5
        parent=bpy.data.objects.new(trim('组 %03d · %s'%(j,name)),None)
        parent.empty_display_type='PLAIN_AXES'
        parent.empty_display_size=.23
        parent.location=center
        parent['Assembly']=name
        columns[k].objects.link(parent)
        for obj,mi,ma in parts:
            obj.parent=parent
            obj.location-=Vector(center)
    # Put the transform pivot at the centre of each room, not the campus datum.
    pivot=vec((21.94,5.493,-19.845))
    columns[4].instance_offset=pivot
    for room,offset in COPY.items():
        obj=bpy.data.objects.new(room+'  教室 · 203 的实例',None)
        obj.instance_type='COLLECTION'
        obj.instance_collection=columns[4]
        obj['Classroom']=room
        obj.empty_display_size=.65
        obj.location=pivot+vec(offset)
        columns[5].objects.link(obj)
    if ledger:
        index=bpy.data.texts.new(PROVENANCE)
        index.write(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
        index.cursor_set(0)
        for k,keys in AREA_CUES.items():columns[k]['Area cues']=keys
        index=bpy.data.texts.new(AREA_INDEX)
        index.write(area_index(ledger))
        index.cursor_set(0)
    camera_set(scene,columns,ledger)
    setup_view(scene)
    doc=bpy.data.texts.new('00  开始核对.txt')
    doc.write(HELP)
    doc.cursor_set(0)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':area.spaces.active.text=doc
    bpy.context.view_layer.update()
    print('assemblies',len(parents),'materials',len(materials),'cameras',len(bpy.data.cameras),flush=True)
    dest.parent.mkdir(parents=True,exist_ok=True)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=True,relative_remap=False)
    require('FINISHED' in result and dest.exists(),'save failed')
    print('SAVED',dest,dest.stat().st_size,file_sha(dest),flush=True)

def validate(path,report,expected,ledger):
    scene=bpy.context.scene
    groups,table=load_data(path,expected)
    require(scene['campus.mesh SHA256']==expected,'stored mesh hash differs')
    require(scene['Campus.gxp SHA256']==file_sha(path),'source mismatch')
    obs=[o for o in scene.objects if o.type=='MESH']
    require(len(groups)==len(obs)==len(bpy.data.meshes),'object count mismatch')
    errors=dict(position=0.,uv=0.,indirect=0.)
    tally=dict(vertices=0,triangles=0)
    for i,o in enumerate(sorted(obs,key=lambda o:o['GXP index'])):
        b=groups[i]
        require(len(o.users_collection)==1 and o.users_collection[0].name==SECTIONS[section(b)-1],
                'unexpected section: '+o.name)
        require(o['GXP index']==i and o['GXP name']==b.name and o['GXP flags']==b.flags and o['GXP material']==b.material,'batch mismatch')
        m=o.data
        require(o.parent and len(m.vertices)==len(b.v) and len(m.polygons)==len(b.t) and len(m.loops)==b.t.size,'topology size mismatch')
        require(m.has_custom_normals and len(m.uv_layers)==2 and len(m.materials)==1 and m.materials[0]['GXP material']==b.material,'surface mismatch')
        require(np.allclose(np.array(o.matrix_world)[:3,:3],np.eye(3)),'unexpected rotation or scale')
        co=np.empty((len(b.v),3),dtype='f4')
        m.vertices.foreach_get('co',co.ravel())
        co+=np.array(o.matrix_world.translation,dtype='f4')
        errors['position']=max(errors['position'],float(np.max(np.abs(co-xyz(b.v[:,:3])))))
        fid=np.empty(len(m.loops),dtype='i4')
        m.loops.foreach_get('vertex_index',fid)
        require(np.array_equal(fid,b.t.ravel()),'triangle index mismatch')
        for k,key in enumerate(('uv','indirect')):
            uv=np.empty((len(fid),2),dtype='f4')
            m.uv_layers[k].data.foreach_get('uv',uv.ravel())
            target=np.ascontiguousarray(b.v[fid,6+2*k:8+2*k])
            target[:,1]=1.-target[:,1]
            errors[key]=max(errors[key],float(np.max(np.abs(uv-target))))
        tally['vertices']+=len(co)
        tally['triangles']+=len(m.polygons)
    require(errors['position']<.0001 and errors['uv']==errors['indirect']==0,'coordinate mismatch')
    needed={image_id(b) for b in groups}-{''}
    for key in needed:
        img=bpy.data.images.get(key)
        require(img and img.packed_file and hashlib.sha256(img.packed_file.data).digest()==hashlib.sha256(table[key]).digest(),'packed map mismatch: '+key)
    copies=[o for o in scene.objects if o.instance_type=='COLLECTION']
    require(sorted(o['Classroom'] for o in copies)==sorted(COPY),'classroom order')
    for o in copies:
        col=o.instance_collection
        require(col.name==SECTIONS[3] and (o.location-col.instance_offset-vec(COPY[o['Classroom']])).length<.00001,'classroom transform')
    template=[o for o in obs if o['GXP name'].startswith('CL8H')]
    require(set([o for o in bpy.data.collections[SECTIONS[3]].objects if o.type=='MESH'])==set(template),'wrong classroom membership')
    if ledger:
        require(json.loads(bpy.data.texts[PROVENANCE].as_string())==ledger,'evidence ledger mismatch')
        require(bpy.data.texts[AREA_INDEX].as_string()==area_index(ledger),'evidence lookup mismatch')
        for k,keys in AREA_CUES.items():
            require(bpy.data.collections[SECTIONS[k-1]]['Area cues']==keys,'section cue mismatch')
    views=list(cameras(ledger))
    require(len(views)==len(scene.timeline_markers)==len(bpy.data.cameras),'missing view')
    require(len(bpy.data.texts[CAM_INDEX].as_string().splitlines())==len(views)+3,'camera index mismatch')
    for frame,(title,slug,eye,aim,wide,ref) in enumerate(views,1):
        scene.frame_set(frame)
        o=scene.camera
        fwd=o.matrix_world.to_quaternion()@Vector((0,0,-1))
        require(o['Camera ID']==slug and o['Film cue']==ref and (o.location-eye).length<.0001 and (fwd-(aim-eye).normalized()).length<.0001,'framing mismatch: '+slug)
        if not wide:require(abs(o.data.angle_y-math.radians(61.))<.0001,'lens')
    scene.frame_set(1)
    result=dict(blender=bpy.app.version_string,blend_sha256=file_sha(Path(bpy.data.filepath)),gxp_sha256=file_sha(path),
                mesh_sha256=expected,groups=len(obs),**tally,instances=len(copies),template_batches=len(template),
                triangles_with_instances=tally['triangles']+len(copies)*sum(len(o.data.polygons) for o in template),
                sections={s:sum(o.type=='MESH' for o in bpy.data.collections[s].objects) for s in SECTIONS},
                stations=len(ledger.get('stations',[])),claims=len(ledger.get('claims',[])),
                indexed_mesh_sections=len(AREA_CUES) if ledger else 0,
                area_claims=len(set(' '.join(AREA_CUES.values()).split())) if ledger else 0,
                cameras=len(views),packed_base_maps=len(needed),max_errors=errors,all_triangle_indices_match=True)
    if report:report.write_text(json.dumps(result,indent=2)+'\n','utf8')
    print('PASS reopened work file',json.dumps(result),flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gxp',type=Path)
    cmd=parser.add_mutually_exclusive_group(required=True)
    cmd.add_argument('--out',type=Path)
    cmd.add_argument('--check',action='store_true')
    parser.add_argument('--report',type=Path)
    parser.add_argument('--ledger',type=Path,help='v13 atlas ledger.json: embed records and station cameras')
    parser.add_argument('--mesh-sha256',help='expected SHA-256 of uncompressed campus.mesh; otherwise read adjacent survey12.json')
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    expected=a.mesh_sha256 or json.loads(a.gxp.with_name('survey12.json').read_text('utf8'))['mesh_sha256']
    ledger=json.loads(a.ledger.read_text('utf8')) if a.ledger else {}
    if a.ledger:
        require(ledger.get('version')==13 and ledger['stations'] and ledger['claims'],'wrong ledger')
        require(ledger['sources']['M30']['sha256']==ledger['closeups']['sha256']==expected,
                'ledger cut plans and packaged mesh must be from the same build')
        require(set(' '.join(AREA_CUES.values()).split())=={r['id'] for r in ledger['claims']},
                'section index must cover all ledger claims')
    if a.out:build(a.gxp.resolve(),a.out.resolve(),expected,ledger)
    else:validate(a.gxp.resolve(),a.report,expected,ledger)

if __name__=='__main__':main()
