#!/usr/bin/env python3
"""Native acceptance tests for stand-alone builds of Ice Echo. Run inside Blender 4.5.18 in the background.

blender -b IceEcho.blend --disable-autoexec --python-exit-code 10 -P VerifyIceEcho.py -- --deep
No scene is saved. The optional JSON report must use a new file name.
"""
import argparse,binascii,csv,hashlib,json,math,os,runpy,shutil,struct,subprocess,sys,wave,zlib
from pathlib import Path
from collections import Counter
import bpy
import numpy as np
from mathutils import Vector as V

root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--deep',action='store_true',help='Inspect evaluated geometry at every frame.')
parser.add_argument('--report',type=Path,help='Optional output JSON, written only on success. Must not already exist.')
options=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not bpy.app.background:raise RuntimeError('Please run the verifier in a separate Blender background process.')
if options.report and options.report.exists():raise FileExistsError('Choose an unused report path.')
report={'blender':bpy.app.version_string,'checks':[],'results':{}}
def need(ok,why):
    if not ok:raise AssertionError(why)
def passed(label,detail):
    report['checks'].append(label)
    report['results'][label]=detail
    print(f'PASS {len(report["checks"]):02d} {label}',flush=True)
def near(x,y,eps=1.e-5):
    return abs(float(x)-float(y))<=eps
def table(filename):
    return json.loads((root/filename).read_text(encoding='utf-8'))
def arr(collection,prop,n=1,kind=np.float32):
    data=np.empty(len(collection)*n,kind)
    collection.foreach_get(prop,data)
    return data.reshape((-1,n)) if n>1 else data
def digest(path):
    h=hashlib.sha256()
    with path.open('rb')as f:
        for part in iter(lambda:f.read(1048576),b''):h.update(part)
    return h.hexdigest()
def anim_channels(action):
    return [fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]

shots=['S01 | Traverse','S02 | Sounding','S03 | Call']
master='00 | Ice Echo'
need(set(bpy.data.scenes.keys())==set(shots+[master]),'Missing master or linked shot scene')
s=bpy.data.scenes[master]
bpy.context.window.scene=s
s.frame_set(1)
objs=s.objects
arm=objs['RIG | Traverse']
bones=arm.pose.bones
mesh=[o for o in objs if o.type=='MESH']
grooms=[o for o in objs if o.type=='CURVES']
actor=[o for o in mesh if any(m.type=='ARMATURE'for m in o.modifiers)]
need(len(objs)==625 and len(mesh)==609 and len(grooms)==8 and len(actor)==506,'Unexpected object inventory')
need((s.frame_start,s.frame_end)==(1,156),'Master frame range')
markers=sorted((m.frame,m.camera.name)for m in s.timeline_markers if m.camera)
need(markers==list(zip((1,53,105),shots)),'Camera binding at master cuts')
for i,label in enumerate(shots):
    a,b=1+i*52,52+i*52
    shot=bpy.data.scenes[label]
    need((shot.frame_start,shot.frame_end)==(a,b),'Shot range '+label)
    need(shot.camera==objs[label] and shot.render.filepath==f'//../04_render/S0{i+1}/IceEcho_','Production camera or path '+label)
    need(len(shot.objects)==len(objs) and all(shot.objects.get(o.name)==o for o in objs),'Unlinked asset '+label)
    c=shot.camera
    need(c.data.dof.use_dof and c.animation_data and c.data.animation_data,'Camera lacks animation '+label)
    channels=anim_channels(c.animation_data.action)
    need({fc.data_path for fc in channels}=={'lens','dof.focus_distance','location','rotation_euler'},'Incomplete camera controls')
    need(len(channels)==8 and all(len(fc.keyframe_points)>=3 for fc in channels),'Missing camera keyframes')
for sc in bpy.data.scenes:
    r=sc.render
    need((r.fps,r.fps_base,r.resolution_x,r.resolution_y,r.resolution_percentage)==(24,1.,1920,1080,100),'Timing or raster')
    need(r.image_settings.file_format=='PNG' and r.image_settings.color_depth=='16' and r.image_settings.color_mode=='RGB','PNG settings')
    need(r.engine=='CYCLES' and sc.cycles.samples==32 and sc.cycles.seed==7187 and sc.cycles.use_denoising,'Cycles settings')
    need(sc.view_settings.view_transform=='AgX' and sc.view_settings.look=='AgX - Medium High Contrast','AgX look')
    need(near(sc.unit_settings.scale_length,.01)and sc.unit_settings.system=='METRIC','Centimetre scale')
    need(r.use_motion_blur and near(r.motion_blur_shutter,.219),'Camera shutter')
passed('01_linked_shots',{'cuts':markers,'frames':156,'fps':24,'seconds':6.5,'objects':len(objs)})
need(not bpy.utils.blend_paths() and not bpy.data.libraries and not bpy.data.images and not bpy.data.texts,'Unexpected external dependency or embedded script')
need(not bpy.data.volumes and not bpy.data.cache_files and not bpy.data.node_groups,'External simulation or geometry dependencies')
for name in ('actions','materials','meshes','cameras','worlds','collections','objects','armatures','lights','hair_curves'):
    need(all(x.users>0 for x in getattr(bpy.data,name)),'Unused data in '+name)
need(all(o.type in {'MESH','CURVES','ARMATURE','CAMERA','LIGHT'} for o in objs),'Unexpected object type')
need(all(not o.data.uv_layers for o in mesh),'An unexpected UV layout was introduced')
need(len(bpy.data.collections)==25 and len(bpy.data.actions)==25,'Lost collection or action')
passed('02_self_contained',{'external_paths':0,'textures':'native procedural and vertex attributes','actions':25,'collections':25})
parts={}
for name in ['04 | Clothing','05 | Field kit']:
    for group in bpy.data.collections[name].children:
        parts[group.name]=len(group.objects)
        need(group.objects[:]and not group.hide_render and all(not o.hide_render for o in group.objects),'Hidden equipment '+group.name)
need(len(parts)==10 and sum(parts.values())==465,'Detachable clothing and kit groups')
slots=Counter(m.type for o in mesh for m in o.modifiers)
need(slots==Counter(ARMATURE=506,BEVEL=349,SOLIDIFY=111,WELD=6),'Unexpected modifier count')
need(sum('RestCM'in o.data.attributes for o in mesh)==286,'Missing undeformed textile coordinates')
need(sum('Albedo'in o.data.attributes for o in mesh)==9,'Missing surface colour')
for m in bpy.data.materials:
    need(m.use_nodes and any(n.type=='OUTPUT_MATERIAL' and n.is_active_output for n in m.node_tree.nodes),'No output '+m.name)
    need(not any(n.type in ('TEX_IMAGE','TEX_ENVIRONMENT')for n in m.node_tree.nodes),'Unexpected texture file '+m.name)
for name in ('Leather | tan palm','Shell | carmine nylon','Metal | titanium','Skin | high latitude'):
    nodes=bpy.data.materials[name].node_tree.nodes
    n=next(t for t in nodes if t.type=='BSDF_PRINCIPLED')
    if name.startswith('Metal'):need(n.inputs['Metallic'].default_value>.8,'Titanium lost metallic response')
    else:need(n.inputs['Normal'].is_linked and n.inputs['Base Color'].is_linked,'Missing surface detail '+name)
passed('03_components_and_pbr',{'parts':parts,'materials':len(bpy.data.materials),'modifiers':dict(slots)})
face=objs['Face | skin']
need(len(face.data.vertices)==98712 and len(face.data.polygons)==98164,'Facial topology')
for side in ['L','R']:
    for prefix in ['Eye | sclera.','Eye | iris and pupil.','Eye | tear duct.','Ear | helix.']:
        need(objs[prefix+side]in actor,'Missing bound eye or ear '+prefix+side)
    keys=objs['Eye | iris and pupil.'+side].data.shape_keys
    need(keys and 'Read meter'in keys.key_blocks and 'Sight line'in keys.key_blocks and keys.animation_data.action,'Missing eye tracking')
for n in ['Mouth | gum','Mouth | tongue','Mouth | vault','Tooth | upper','Tooth | lower']:
    need(objs[n]in actor,'Missing oral component '+n)
need(sum(o.name.startswith('Tooth |')for o in actor)==16,'Visible dental arcades')
need(len({objs[n].active_material for n in ['Eye | iris and pupil.L','Eye | sclera.L','Mouth | gum','Mouth | tongue','Mouth | vault','Tooth | upper']})==6,'Eye and oral materials must remain independent')
passed('04_anatomy',{'eye_objects':6,'oral_objects':20,'visible_teeth':16,'skin_vertices':98712})
strands=Counter()
for o in grooms:
    d=o.data
    need(o.parent==arm and o.parent_type=='BONE' and o.parent_bone in bones,'Unbound hair '+o.name)
    need(np.isfinite(arr(d.position_data,'vector',3)).all() and np.min(arr(d.attributes['radius'].data,'value'))>0,'Hair geometry '+o.name)
    strands[o.name.split(' |')[0]]+=len(d.curves)
need(strands==Counter(Hair=24239,Brow=1536,Hood=32961),'Missing hair curves')
for o in actor:
    if o.name.startswith('Lash |'):
        need(len(o.data.vertices)%30==0,'Lash fibre geometry')
        strands['Lash']+=len(o.data.vertices)//30
    if o.name=='Beard | cropped':
        need(len(o.data.vertices)%16==0,'Beard fibre geometry')
        strands['Beard']+=len(o.data.vertices)//16
need(strands['Lash']==288 and strands['Beard']==6925,'Fibre mesh count')
passed('05_groom',dict(strands))
need(len(bones)==63 and sum(b.use_deform for b in arm.data.bones)==54,'Skeleton')
constraints=Counter(c.type for b in bones for c in b.constraints)
need(constraints==Counter(IK=4,COPY_ROTATION=4,LIMIT_ROTATION=31),'Constraint inventory')
for side in ('L','R'):
    for bone_name,controller,pole in [('Shin','Foot_CTRL','KneeGuide'),('Forearm','Hand_CTRL','ElbowGuide')]:
        c=bones[bone_name+'.'+side].constraints[0]
        need(c.type=='IK' and c.chain_count==2 and c.target==arm and c.subtarget==controller+'.'+side and not c.use_stretch and
             c.pole_target==arm and c.pole_subtarget==pole+'.'+side and not c.mute and near(c.influence,1.),'Broken IK '+bone_name+side)
drivers=[]
for o in actor:
    keys=o.data.shape_keys
    if not keys or not keys.animation_data:continue
    for fc in keys.animation_data.drivers:
        d=fc.driver
        need(d.type=='AVERAGE' and len(d.variables)==1 and not fc.mute and d.is_valid,'Invalid driver '+o.name)
        v=d.variables[0]
        key=fc.data_path.split('"')[1]
        need(v.type=='SINGLE_PROP' and v.targets[0].id==arm and v.targets[0].data_path=='["'+key+'"]','Wrong expression target')
        drivers.append((keys.key_blocks[key],key))
need(Counter(k for _,k in drivers)==Counter(Blink=5,Focus=5,Call=12),'Facial channel count')
need(all(bpy.data.actions[a.name] and all(not f.mute for f in anim_channels(a))for a in bpy.data.actions),'Muted animation')
passed('06_controls',{'bones':len(bones),'deforming_bones':54,'constraints':dict(constraints),'drivers':len(drivers)})
def scan_geometry(o,m,inspect_base=False):
    points=arr(m.vertices,'co',3)
    if inspect_base:
        need(not m.validate(verbose=False,clean_customdata=False),'Invalid mesh '+o.name)
        need(len(m.materials) and max(arr(m.polygons,'material_index',1,np.int32))<len(m.materials),'Material indices '+o.name)
    faces=arr(m.polygons,'area')
    links=arr(m.edges,'vertices',2,np.int32)
    lengths=(points[links[:,0]]-points[links[:,1]])**2
    need(np.isfinite(points).all() and np.isfinite(faces).all() and np.min(faces)>1.e-15 and np.min(np.sum(lengths,axis=1))>1.e-16,
         f'Collapsed or invalid geometry in {o.name} at {s.frame_current}')
weighted=0
mixed=0
all_faces=0
quads=0
for o in mesh:
    scan_geometry(o,o.data,True)
    all_faces+=len(o.data.polygons)
    quads+=int(np.count_nonzero(arr(o.data.polygons,'loop_total',kind=np.int32)==4))
    for mat in o.data.materials:
        for n in mat.node_tree.nodes:
            if n.type=='ATTRIBUTE' and n.attribute_name=='RestCM':
                need('RestCM'in o.data.attributes,'Missing material coordinate '+o.name)
    if o not in actor:continue
    need(o.modifiers[0].type=='ARMATURE' and o.modifiers[0].object==arm and o.modifiers[0].show_render and
        o.modifiers[0].show_viewport and o.modifiers[0].use_deform_preserve_volume,'Skin modifier '+o.name)
    need(all(g.name in bones and bones[g.name].bone.use_deform for g in o.vertex_groups),'Unknown bone '+o.name)
    for vert in o.data.vertices:
        weighted+=1
        mixed+=int(len(vert.groups)>1)
        need(sum(g.weight for g in vert.groups)==1.,'Non-normalized vertex '+o.name)
need(mixed==101953 and weighted==569751,'Skin partition')
passed('07_base_and_weights',{'mesh_vertices':sum(len(o.data.vertices)for o in mesh),'polygons':all_faces,'quads':quads,
                            'weighted_vertices':weighted,'blended_vertices':mixed,'weight_sum':1.})
# Sample actual solved bones, key blocks and the transformed probe mesh, rather than trusting key counts.
events={1,21,26,36,52,53,67,71,74,79,80,88,94,97,104,105,112,123,134,149,156}
stamped={}
tip_mesh=objs['Lance | point']
tip=[]
errors=[]
glove_error=[]
point_error=[]
marker=[]
pupil=[]
monitor=[]
foot=[]
cap=[]
sweep=[]
lance_index=[]
evaluated=0
deformed=[o for o in mesh if o.modifiers or o.data.shape_keys]
for frame in range(1,157):
    s.frame_set(frame)
    need(s.camera.name==shots[(frame-1)//52],f'Cut at {frame}')
    dep=bpy.context.evaluated_depsgraph_get()
    if options.deep or frame in events:
        for o in deformed:scan_geometry(o,o.evaluated_get(dep).data)
        evaluated+=1
    p=arm.matrix_world@bones['Lance'].head
    pole=(bones['Lance'].tail-bones['Lance'].head).normalized()
    ref=p+arm.matrix_world.to_3x3()@pole*119.514
    object_tip=tip_mesh.evaluated_get(dep)
    pts=arr(object_tip.data.vertices,'co',3)
    measured=object_tip.matrix_world@V(pts[:24].astype(np.float64).mean(0))
    point_error.append(float((ref-measured).length))
    need(point_error[-1]<.00025,"Lance geometry disconnected from rig")
    tip.append(measured[:])
    glove_error.append(float((bones['Hand.R'].tail-bones['Lance'].head).length))
    errors.append([(bones[b+'.'+side].tail-bones[c+'_CTRL.'+side].head).length
        for b,c in [('Shin','Foot'),('Forearm','Hand')]for side in ['L','R']])
    marker.append([arm[c]for c in ['Blink','Focus','Call']])
    for block,name in drivers:
        need(near(block.value,arm[name]),f'Unresponsive shape key {block.name} at {frame}')
    pupil.append(objs['Eye | iris and pupil.L'].data.shape_keys.key_blocks['Read meter'].value)
    monitor.append(bpy.data.materials['Monitor | phosphor'].node_tree.nodes['Polar light'].inputs['Emission Strength'].default_value)
    lance_index.append(bpy.data.materials['Probe | indicator'].node_tree.nodes['Polar light'].inputs['Emission Strength'].default_value)
    foot.append([bones['Foot_CTRL.R'].head[:],bones['Foot_CTRL.L'].head[:]])
    cap.append(objs['Shelf | penetration rim'].data.shape_keys.key_blocks['Pressed'].value)
    sweep.append([bones['Pelvis'].head.z,bones['Hand_CTRL.L'].head.z,bones['Head'].head.z])
    if frame in events:
        stamped[str(frame)]={'probe_tip_cm':[round(q,6) for q in measured],'expression':[round(v,5)for v in marker[-1]],
                 'wrist_cm':[round(v,4)for v in bones['Hand_CTRL.L'].head],'camera':s.camera.name[:3]}
    if frame%26==0:print('INSPECTED',frame,flush=True)
tip=np.asarray(tip);marker=np.asarray(marker);foot=np.asarray(foot);span=np.ptp(np.array(sweep),axis=0)
e=np.max(errors,axis=0)
need(e[:2].max()<.008 and e[2:].max()<.0001 and max(glove_error)<.00001,'IK or lance grip error')
need(span[0]>15. and span[1]>26. and span[2]>15.,'Body movement missing')
need(np.max(foot[:36,0,2])-foot[0,0,2]>15. and np.max(foot[:,1,2])-foot[0,1,2]>4.,'Missing step')
need(np.max(np.ptp(foot[35:,0,:],axis=0))<.001 and np.max(np.ptp(foot[55:,1,:],axis=0))<.001,'Sliding planted foot')
passed('08_full_body_motion',{'frames':156,'evaluated_geometry_frames':evaluated,
       'max_ik_error_mm':(e*10.).round(7).tolist(),'max_grip_error_mm':round(max(glove_error)*10.,7),
       'pelvis_left_wrist_head_span_cm':span.round(4).tolist()})
drift=np.ptp(tip[52:,:2],axis=0)
need(max(point_error)<.00025,'Lance geometry disconnected from rig')
need(np.min(tip[:52,2])>.1 and abs(tip[52,2])<.001 and np.max(tip[52:,2])<.001,'Probe contact timing')
need(int(np.argmin(tip[:,2]))==73 and near(tip[73,2],-20.701,.0009),'Insertion depth or timing')
need(np.max(drift)<.00012 and near(cap[52],0.) and near(cap[73],1.),'Probe slipped or crust animation changed')
need(np.linalg.norm(tip[52,:2]-[-29.94,-54.092])<.0004,'Probe missed the snow collar')
passed('09_lance_and_snow',{'contact':53,'deepest_frame':74,'depth_cm':round(float(-tip[73,2]),6),
       'tip_to_rig_max_error_mm':round(max(point_error)*10.,7),'post_contact_xy_span_mm':(drift*10.).round(7).tolist()})
need(near(marker[25,0],1.) and near(marker[111,0],1.) and near(marker[70,1],.973) and near(marker[133,2],.962),'Facial performance')
need(max(pupil[96:110])>.98 and max(pupil[:75])<.001 and min(pupil[116:])<.001,'Eye tracking')
need(near(monitor[97],4.716) and near(lance_index[77],4.161),'Sensor pulse')
passed('10_face_and_readout',{'channels':['Blink','Focus','Call'],'samples':stamped})
s.frame_set(1)
# Inline the same native fingerprint function and the eight production digests.
"""Data fingerprints for comparing two independently saved Blender scenes.

This compares content, independent of compression stream, file name and session UUID.
"""
import bpy
import hashlib
import json
import numpy as np

def fingerprint():
    s=bpy.data.scenes['00 | Ice Echo']
    s.frame_set(1)
    groups={}
    def start(tag):
        groups[tag]=hashlib.sha256()
        def push(x):
            if isinstance(x,np.ndarray):b=x.tobytes()
            else:b=json.dumps(x,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode('utf-8')
            groups[tag].update(len(b).to_bytes(8,'big'))
            groups[tag].update(b)
        return push
    def pull(collection,key,n=1,dtype='<f4'):
        values=np.empty(len(collection)*n,dtype=dtype)
        collection.foreach_get(key,values)
        return values
    geometry=start('mesh_and_material_slots')
    surface=start('surface_data')
    controls=start('bones_and_weights')
    optical=start('cameras')
    action=start('actions')
    hair=start('curves')
    shape=start('shape_keys')
    layout=start('collections')
    for c in sorted(bpy.data.collections,key=lambda a:a.name):
        layout([c.name,sorted(x.name for x in c.children),sorted(x.name for x in c.objects)])
    for o in sorted(s.objects,key=lambda x:x.name):
        if o.type=='MESH':
            d=o.data
            geometry([o.name,d.name,list(o.location),list(o.rotation_euler),list(o.scale),[m.name for m in d.materials],
                      [[m.name,m.type]for m in o.modifiers]])
            geometry(pull(d.vertices,'co',3))
            geometry(pull(d.edges,'vertices',2,'<i4'))
            geometry(pull(d.loops,'vertex_index',1,'<i4'))
            geometry(pull(d.polygons,'loop_total',1,'<i4'))
            geometry(pull(d.polygons,'material_index',1,'<i4'))
            for k,t,m in [('RestCM','vector',3),('Albedo','color',4)]:
                if k in d.attributes:
                    surface([o.name,k])
                    surface(pull(d.attributes[k].data,t,m))
            if d.shape_keys:
                for key in d.shape_keys.key_blocks:
                    shape([o.name,key.name]);shape(pull(key.data,'co',3))
            if o.vertex_groups:
                controls([o.name,[x.name for x in o.vertex_groups]])
                counts=np.array([len(v.groups)for v in d.vertices],np.uint8)
                weights=np.array([(g.group,g.weight)for v in d.vertices for g in v.groups],dtype='<f4')
                controls(counts);controls(weights)
        if o.type=='CURVES':
            hair([o.name,o.parent_bone,len(o.data.curves),len(o.data.points)])
            hair(pull(o.data.position_data,'vector',3))
            hair(pull(o.data.attributes['radius'].data,'value'))
        if o.type=='ARMATURE':
            for b in o.data.bones:
                controls([b.name,b.parent.name if b.parent else None,list(b.head_local),list(b.tail_local),
                          list(np.array(b.matrix_local).ravel()),b.use_deform])
        if o.type=='CAMERA':
            optical([o.name,o.data.dof.use_dof,o.data.dof.aperture_fstop,o.data.sensor_width,o.data.clip_end])
    for m in sorted(bpy.data.materials,key=lambda a:a.name):
        surface([m.name,list(m.diffuse_color)])
        if m.use_nodes:
            for n in sorted(m.node_tree.nodes,key=lambda a:a.name):
                surface([n.name,n.type,[(i.identifier,[(link.from_node.name,link.from_socket.identifier)for link in i.links])for i in n.inputs]])
                for socket in n.inputs:
                    if socket.is_linked or not hasattr(socket,'default_value'):continue
                    x=socket.default_value
                    if isinstance(x,(str,float,int,bool)):surface(x)
                    elif hasattr(x,'__iter__') or hasattr(x,'__len__'):surface(list(x))
    for a in sorted(bpy.data.actions,key=lambda a:a.name):
        action([a.name,[slot.name_display for slot in a.slots]])
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        action([curve.data_path,curve.array_index,curve.extrapolation])
                        action([[list(p.co),list(p.handle_left),list(p.handle_right),p.interpolation]for p in curve.keyframe_points])
    return {tag:h.hexdigest()for tag,h in groups.items()}


native=fingerprint()
need(native=={
    "actions": "063b2475de30d6de134dd76ad047a0a9e97d1f8912b102635cc617c709b1af07",
    "bones_and_weights": "985748a36944812b722548cec5cd9d13a617b4f137139700a7b89ea30616935a",
    "cameras": "93efd1f1c89367ef139c2b2bf620b11a437e570da89b64e86421a4184700433e",
    "collections": "cc6b1fc7b5d4ce0af94ba1a1c9010a71b1f7533d7593b0a409c3cbb9ca8d6612",
    "curves": "6345a332f5e708dc526eaebbefae373ed5299acf8b3b6a10016f9a16c63254d3",
    "mesh_and_material_slots": "c5f9d0ea1819caebf3043a5510b28639f79beb37475abb4972c0ad978b8e83d8",
    "shape_keys": "d603d8bd49fec0ee6d150cb62d25f2e1d3f6e363d7f052299a6aed23a0319363",
    "surface_data": "8c9383bb83a0c7f0df34c9158b8f06fda3cb61b5018eebd03a6bed63e8d18bdf"
},'Rebuilt asset fingerprint mismatch')
passed('11_production_fingerprints',native)
report['passed']=len(report['checks'])
report['mode']={'package':False,'deep':options.deep}
print('ICE_ECHO_OK',report['passed'],json.dumps(report['mode']))
if options.report:
    options.report.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
