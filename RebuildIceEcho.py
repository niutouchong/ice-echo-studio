"""Reconstruct a fresh editable asset, without reading the supplied .blend.
Run with factory startup in Blender 4.5.18, background only. Existing files are protected.
"""
from pathlib import Path
import bpy,sys,argparse
if not bpy.app.background:raise RuntimeError('Start Blender in the background with factory startup and no scene file.')
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--target',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
rebuild_target=a.target.resolve()
if rebuild_target.exists() or rebuild_target.suffix.lower()!='.blend':
    raise FileExistsError('Choose an unused .blend destination.')
if bpy.data.filepath:raise RuntimeError('No source scene is required. Please close the input file.')
rebuild_target.parent.mkdir(parents=True,exist_ok=True)
here=Path(__file__).resolve().parent

# This single-file edition concatenates the 19 production scripts in their original evaluation order.

# --- 02_assets/source/setup.py  /  SHA256 edcbc7cb794a6b6a9e5a1dd4aff27a295e026832a1c7f9f26dc459eb06331ad4 ---
import bpy,math,numpy as np,sys,random,os
from math import pi,tau,sin,cos,acos,asin,atan2,atan,radians,degrees,sqrt,exp
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='00 | Ice Echo'
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.045
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=24;s.render.fps_base=1.;s.frame_start=1;s.frame_end=156
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16';s.render.image_settings.compression=23
s.render.filepath='//../04_render/Review/Echo_'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.01;s.unit_settings.length_unit='CENTIMETERS'
if s.sequence_editor:s.sequence_editor_clear()
for t in dir(s.render):
 if t.startswith('use_stamp') and isinstance(getattr(s.render,t),bool):setattr(s.render,t,False)
for screen in bpy.data.screens:
 for a in screen.areas:
  for sp in a.spaces:
   if sp.type=='FILE_BROWSER' and sp.params:
    sp.params.directory=b' '*972;sp.params.directory=b'//'
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
EYE=V((0.,-.816,168.241))
prng=np.random.default_rng(2707187)
rng=random.Random(718727)
def unit(x):return max(0.,min(1.,x))
def smooth(x):
 t=unit(x);return t*t*(3.-2.*t)
def saturation(t):
 u=np.clip(t,0,1);return u*u*(3-2*u)
def gau(z,mid,r):return np.exp(-((z-mid)/r)**2)
def spot(x,y,cx,cy,sx,sy):return np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
def sq(x,q):return np.sign(x)*np.abs(x)**q
def hor(a):return X*cos(a)+Y*sin(a)
def fit(table):
 a=np.array(table,dtype=np.float64)
 xx=a[:,0];yy=a[:,1:];g=np.diff(yy,axis=0)/np.diff(xx)[:,None];m=np.empty_like(yy)
 m[0]=g[0];m[-1]=g[-1]
 mid=(yy[2:]-yy[:-2])/(xx[2:]-xx[:-2])[:,None]
 m[1:-1,:]=np.where(g[:-1]*g[1:]>0,np.sign(mid)*np.minimum(np.abs(mid),1.786*np.minimum(np.abs(g[:-1]),np.abs(g[1:]))),0.)
 def fn(z):
  k=np.clip(np.searchsorted(xx,z,side='right')-1,0,len(xx)-2);h=xx[k+1]-xx[k]
  t=np.clip((z-xx[k])/h,0,1)[...,None]
  d=yy[k]*(2*t**3-3*t*t+1)+yy[k+1]*(-2*t**3+3*t*t)+h[...,None]*(m[k]*(t**3-2*t*t+t)+m[k+1]*(t**3-t*t))
  return np.moveaxis(d,-1,0)
 return fn
def sample(points,t):
 t=unit(float(t))*(len(points)-1);i=min(len(points)-2,int(t));t-=i
 a=points[max(0,i-1)];b=points[i];c=points[i+1];d=points[min(len(points)-1,i+2)]
 return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))
def album(label,parent=None):
 co=bpy.data.collections.new(label);(parent or s.collection).children.link(co);return co
controls=album('01 | Controls')
anatomy=album('02 | Anatomy')
cranium=album('A | Face and ears',anatomy)
ocular=album('B | Eye units',anatomy)
oral=album('C | Mouth and jaw',anatomy)
groom=album('03 | Grooming')
crop=album('A | Crown and sideburns',groom)
brows=album('B | Eyebrows',groom)
lashes=album('C | Eyelashes',groom)
whiskers=album('D | Stubble',groom)
clothes=album('04 | Clothing')
coat=album('A | Expedition parka',clothes)
hood=album('B | Wind hood',clothes)
legs=album('C | Insulated trousers',clothes)
boots=album('D | Crampon boots',clothes)
hands=album('E | Mitts',clothes)
outfit=album('05 | Field kit')
goggles=album('A | Glacier goggles',outfit)
pack=album('B | Rucksack',outfit)
safety=album('C | Webbing',outfit)
instrument=album('D | Ice lance',outfit)
meter=album('E | Wrist terminal',outfit)
stage=album('06 | Ice field')
cameras=album('07 | Shots')
lighting=album('08 | Light')
roles={};morphs=[];strands_count=Counter()
def place(co,n,data,at=O,angles=None,owner=None):
 ob=bpy.data.objects.new(n,data);co.objects.link(ob);ob.location=V(at)
 if angles is not None:ob.rotation_euler=angles
 if owner is not None:roles[ob]=owner
 return ob
def mesh(co,n,p,f,m,origin=O,owner=None,smooth=True,col=None,rot=None,indices=None):
 d=bpy.data.meshes.new(n+' | source')
 pp=p.tolist()if isinstance(p,np.ndarray)else p;ff=f.tolist()if isinstance(f,np.ndarray)else f
 d.from_pydata(pp,[],ff);d.update()
 for mat in (m if type(m) in (list,tuple)else[m]):d.materials.append(mat)
 if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(ff),np.bool_))
 if indices is not None:d.polygons.foreach_set('material_index',np.asarray(indices,np.int32).ravel())
 if col is not None:
  attr=d.color_attributes.new(name='Albedo',type='FLOAT_COLOR',domain='POINT')
  c=np.asarray(col,np.float32).reshape(-1,3);assert len(c)==len(pp),n
  attr.data.foreach_set('color',np.column_stack((c,np.ones(len(c),np.float32))).ravel())
 return place(co,n,d,origin,rot,owner)
def quads(xyz,loop=True,flip=False):
 a=np.asarray(xyz);r,c=a.shape[:2]
 ids=np.arange(r*c).reshape(r,c);nexts=np.roll(ids,-1,axis=1)
 f=np.stack((ids[:-1],nexts[:-1],nexts[1:],ids[1:]),-1)
 if not loop:f=f[:,:-1]
 f=f.reshape(-1,4)
 return a.reshape(-1,3),f[:,::-1]if flip else f
def patch(co,n,xyz,m,loop=True,flip=False,**kw):
 pts,fs=quads(xyz,loop,flip)
 return mesh(co,n,pts,fs,m,**kw)
def hems(o,th=.096,b=.0):
 mod=o.modifiers.new('Shell thickness','SOLIDIFY');mod.thickness=th;mod.offset=0
 if b and not o.name.startswith(("Ear | helix","Sleeve | shoulder","Harness | stripe")):bevel(o,b,3,72)
 return o
def bevel(o,r=.069,k=3,limit=36):
 mod=o.modifiers.new('Edge radius','BEVEL');mod.width=r;mod.segments=k;mod.limit_method='ANGLE';mod.angle_limit=radians(limit);mod.harden_normals=True;return o
def morph(ob,states):
 ob.shape_key_add(name='Basis',from_mix=False)
 for name,p in states.items():
  key=ob.shape_key_add(name=name,from_mix=False)
  v=np.asarray(p,np.float32).reshape(-1,3)
  assert len(v)==len(ob.data.vertices)and np.isfinite(v).all(),(ob.name,name)
  key.data.foreach_set('co',v.ravel());morphs.append((ob,name))
 return ob
def rounded(co,name,xyz,r,mat,owner=None,m=34,n=18,rot=None):
 a,b=np.meshgrid(np.arange(m)*tau/m,np.linspace(-pi/2+.024,pi/2-.024,n))
 p=np.stack((r[0]*np.cos(b)*np.cos(a),r[1]*np.cos(b)*np.sin(a),r[2]*np.sin(b)),-1)
 v,f=quads(p);f=f.tolist()+[list(range(m))[::-1],list(range((n-1)*m,n*m))]
 return mesh(co,name,v,f,mat,xyz,owner,rot=rot)
def box(co,name,p,size,mat,owner=None,b=.058,rot=None):
 pts=[[size[j]*(.5 if i&(1<<j)else -.5)for j in range(3)]for i in range(8)]
 f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
 ob=mesh(co,name,pts,f,mat,p,owner,False,rot=rot)
 return bevel(ob,min(b,min(size)*.39)) if b else ob
def disk(co,name,p,n,r,h,mat,owner=None,b=.034,k=28):
 xyz=[[hor(tau*i/k)*r+Z*z for i in range(k)]for z in [-.5*h,.5*h]]
 a,f=quads(xyz)
 ob=mesh(co,name,a,f.tolist()+[list(range(k))[::-1],list(range(k,2*k))],mat,p,owner,rot=V(n).to_track_quat('Z','Y').to_euler())
 ob.data.polygons[-1].use_smooth=False;ob.data.polygons[-2].use_smooth=False
 return bevel(ob,min(b,h*.381,r*.193),3)if b else ob
def cylinder(co,name,p,q,r,mat,owner=None,b=.034,k=28):
 a=V(p);d=V(q)-a;return disk(co,name,a+d*.5,d,r,d.length,mat,owner,b,k)
def hoop(co,name,p,n,r,t,mat,owner=None,k=36,m=9):
 A=V(n).to_track_quat('Z','Y')
 return patch(co,name,[[V(p)+A@(hor(i*tau/k)*(r+t*cos(j*tau/m))+Z*(t*sin(j*tau/m)))for i in range(k)]for j in range(m+1)],mat,owner=owner)
def rope(co,name,points,r,mat,owner=None,n=9,sub=3,origin=O):
 p=[V(i)for i in points];rings=[];u=None
 for t in np.linspace(0,1,(len(p)-1)*sub+1):
  z=(sample(p,t+.0001)-sample(p,t-.0001)).normalized()
  if u is None:u=z.cross(V((.17,.49,.875))).normalized()
  else:u=(u-z*z.dot(u)).normalized()
  v=z.cross(u).normalized()
  rad=max(.0004,sample(r,t))if isinstance(r,(tuple,list,np.ndarray))else r
  c=sample(p,t)
  rings.append([c+(u*cos(j*tau/n)+v*sin(j*tau/n))*rad for j in range(n)])
 return patch(co,name,rings,mat,origin=origin,owner=owner)
def turf(co,name,points,radii,mat,origin=EYE,owner='Head'):
 P=np.array(points,np.float32);count,length=P.shape[:2];assert np.isfinite(P).all()
 d=bpy.data.hair_curves.new(name+' | fibres');d.materials.append(mat);d.add_curves([length]*count)
 d.position_data.foreach_set('vector',P.ravel())
 R=np.broadcast_to(np.asarray(radii,np.float32),(count,length)).copy()
 d.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',R.ravel());d.update_tag()
 strands_count[name]=count
 return place(co,name,d,origin,owner=owner)
def triad(u,v,n):return M((u,v,n)).transposed()
def own(o,b):roles[o]=b;return o


# --- 02_assets/source/skeleton.py  /  SHA256 2fad54ba5d8b5f8ecc00c15193e4344fca0cbd39838cd1b52aa0eca861b77b63 ---
# Centimetre rest pose. Targets sit in root space, independent of the chest.
plans=[];chains=[];rests={};pivots={}
def bone(n,p,q,parent=None,co='Spine',deform=True,roll=None):
 p,q=V(p),V(q);plans.append((n,p,q,parent,co,deform,roll));rests[n]=(p,q)
def hinge(a,c,l1,l2,aim):
 v=c-a;r=v.length;v.normalize()
 x=(r*r+l1*l1-l2*l2)/(2*r);h=math.sqrt(max(.01,l1*l1-x*x))
 d=(aim-v*aim.dot(v)).normalized()
 return a+v*x+d*h
pelvis=V((0.,.099,93.673));neck=V((0.,1.034,161.711))
bone('Master',O,Z*12,None,'Travel',False)
bone('Pelvis',pelvis,(0,.421,104.662),'Master')
bone('Spine',(0,.421,104.662),(0,1.091,122.49),'Pelvis')
bone('Chest',(0,1.091,122.49),(0,.62,143.665),'Spine')
bone('Neck',(0,.62,143.665),neck,'Chest')
bone('Head',neck,(0,1.034,179.273),'Neck')
stick=V((-26.19,-48.54,122.514))
for side,sg in [('L',1.),('R',-1.)]:
 hip=V((sg*9.609,.056,93.041));ankle=V((sg*10.617,.693,9.337))
 knee=hinge(hip,ankle,42.609,42.158,V((.071*sg,-1.,0.)))
 forefoot=ankle+V((sg*2.743,-13.661,-5.82));toe=ankle+V((sg*4.722,-22.172,-5.938))
 shoulder=V((19.961*sg,.176,145.604))
 wrist=V((22.196,-31.514,104.411))if sg>0 else stick+V((-1.428,7.028,-.928))
 palm=wrist+V((-1.613,-7.531,-2.437))if sg>0 else stick
 elbow=hinge(shoulder,wrist,31.29,26.413,V((sg*.656,.591,-1.)))
 pivots[side]={'hip':hip,'ankle':ankle,'knee':knee,'ball':forefoot,'toe':toe,
  'shoulder':shoulder,'elbow':elbow,'wrist':wrist,'palm':palm}
 def sidebone(n,p,q,pa,co,d=True,roll=None):
  bone(n+'.'+side,p,q,pa if pa in ('Master','Chest','Head','Pelvis')else pa+'.'+side,co,d,roll)
 sidebone('Thigh',hip,knee,'Pelvis','Legs')
 sidebone('Shin',knee,ankle,'Thigh','Legs')
 sidebone('Boot',ankle,forefoot,'Shin','Legs',roll=Z)
 sidebone('Toe',forefoot,toe,'Boot','Legs',roll=Z)
 sidebone('Foot_CTRL',ankle,forefoot,'Master','Travel',False,Z)
 kp=(hip+ankle)*.5+V((5.47*sg,-63.,0.))
 sidebone('KneeGuide',kp,kp+Z*5.411,'Master','Guides',False)
 sidebone('Collar',V((sg*2.431,.414,142.168)),shoulder,'Chest','Arms')
 sidebone('Arm',shoulder,elbow,'Collar','Arms')
 sidebone('Forearm',elbow,wrist,'Arm','Arms')
 sidebone('Hand',wrist,palm,'Forearm','Arms',roll=Z)
 sidebone('Hand_CTRL',wrist,palm,'Master','Travel',False,Z)
 ep=(shoulder+wrist)*.5+(elbow-(shoulder+wrist)*.5).normalized()*64.
 sidebone('ElbowGuide',ep,ep+Z*5.162,'Master','Guides',False)
 for lower,effector,target,pole in [('Shin','Boot','Foot_CTRL','KneeGuide'),('Forearm','Hand','Hand_CTRL','ElbowGuide')]:
  chains.append(tuple(n+'.'+side for n in [lower,effector,target,pole]))
 sidebone('Brow',(sg*2.971,-8.53,169.84),(sg*3.012,-8.58,171.396),'Head','Face')
bone('Lance',stick,stick-Z*17.06,'Hand.R','Field')
def two(a,b,t):
 t=unit(t)
 if t<.00001:return {a:1.}
 if t>.99999:return {b:1.}
 return {a:1.-t,b:t}
def along_back(p):
 z=p.z
 for a,b,z0,w in [('Head','Neck',161.72,3.16),('Neck','Chest',145.43,5.9),('Chest','Spine',123.41,8.956),('Spine','Pelvis',105.13,9.4)]:
  if z>z0-w:return two(b,a,smooth((z-z0+w)/(2*w)))
 return {'Pelvis':1.}
def along_coat(p):
 if p.z>133.:return {'Chest':1.}
 return along_back(p)
def along_arm(p,side):
 j=pivots[side];a=j['shoulder'];b=j['elbow'];c=j['wrist']
 t=(p-b).dot(((a-b).normalized()-(c-b).normalized()).normalized())
 if t>9.:return two('Arm.'+side,'Collar.'+side,smooth((p.z-a.z+7.911)/12.367)*.81)
 return two('Arm.'+side,'Forearm.'+side,smooth((6.68-t)/13.727))
def along_leg(p,side):
 j=pivots[side]
 if p.z>75:return two('Pelvis','Thigh.'+side,smooth((101.828-p.z)/18.863))
 if p.z>24:return two('Thigh.'+side,'Shin.'+side,smooth((j['knee'].z+7.194-p.z)/14.769))
 if p.z>10:return two('Shin.'+side,'Boot.'+side,smooth((17.037-p.z)/7.331))
 return two('Boot.'+side,'Toe.'+side,smooth((j['ball'].y+2.66-p.y)/5.401))


# --- 02_assets/source/surfacing.py  /  SHA256 008a14389af59e31bcfb0114183d3f7a72568c8cbbe1031bf75cbfd005422721 ---
import functools
@functools.lru_cache(None)
def rgb(code):
 def channel(s):
  q=int(s,16)/255
  return q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4
 return tuple(channel(code[i:i+2])for i in (0,2,4))
def col(code):return np.array(rgb(code))
def blend(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def shader(name,tone):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb(tone),1.);m.node_tree.nodes.clear()
 return m,m.node_tree
def nd(g,kind,n,x,y,values={},width=184):
 no=g.nodes.new('ShaderNode'+kind);no.label=no.name=n;no.location=(x,y);no.width=width
 for k,v in values.items():
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,no.inputs[k])
  else:no.inputs[k].default_value=v
 return no
def pbr(n,c,rough=.58,metal=0,sss=0,sheen=0,coat=0,albedo=False,speckle=0,glow=0):
 m,g=shader(n,c)
 params={'Base Color':(*rgb(c),1.),'Roughness':rough,'Metallic':metal,'Specular IOR Level':.417,'IOR':1.429,
         'Subsurface Weight':sss,'Subsurface Scale':.142,'Subsurface Radius':(1.,.46,.227),
         'Coat Weight':coat,'Coat Roughness':.093,'Sheen Weight':sheen}
 if albedo:
  attr=nd(g,'VertexColor','Local albedo',-1258,452);attr.layer_name='Albedo';params['Base Color']=attr.outputs[0]
 if speckle:
  t=nd(g,'Attribute','Undeformed surface',-1701,-138);t.attribute_name='RestCM'
  p=t.outputs['Vector']
  low=nd(g,'TexNoise','Vascular tone',-1416,122,{0:p,'Scale':1.828,'Detail':6.321,'Roughness':.681}).outputs[0]
  small=nd(g,'TexNoise','Salt and freckles',-1416,-225,{0:p,'Scale':14.617,'Detail':2.314,'Roughness':.647}).outputs[0]
  pores=nd(g,'TexVoronoi','Pores',-1416,-586,{0:p,'Scale':20.711}).outputs[0]
  tone=nd(g,'ValToRGB','Fine capillaries',-1054,123,{0:low},251)
  tone.color_ramp.elements[0].position=.286;tone.color_ramp.elements[0].color=(.744,.534,.476,1.)
  tone.color_ramp.elements[1].position=.711;tone.color_ramp.elements[1].color=(1.222,1.344,1.312,1.)
  mix=nd(g,'MixRGB','Pigment',-684,383,{0:.581*speckle,1:params['Base Color'],2:tone.outputs[0]});mix.blend_type='MULTIPLY'
  ink=nd(g,'MixRGB','Windburn',-373,397,{0:.19*speckle,1:mix.outputs[0],2:small});ink.blend_type='OVERLAY'
  params['Base Color']=ink.outputs[0]
  pits=nd(g,'MapRange','Pore profile',-986,-548,{0:pores,1:.033,2:.286})
  pit=nd(g,'Bump','Follicle relief',-655,-519,{'Strength':.362*speckle,'Distance':.0049,'Height':pits.outputs[0]})
  params['Normal']=nd(g,'Bump','Skin ridges',-301,-406,{'Strength':.467*speckle,'Distance':.011,'Height':small,'Normal':pit.outputs[0]}).outputs[0]
  params['Roughness']=nd(g,'MapRange','Sebum',-627,-75,{0:low,3:rough-.137,4:rough+.219}).outputs[0]
 if glow:params.update({'Emission Color':(*rgb(c),1.),'Emission Strength':glow})
 q=nd(g,'BsdfPrincipled','Polar light',9,316,params,241)
 nd(g,'OutputMaterial','Finish',342,282,{0:q.outputs[0]});return m
def textile(n,c0,c1,rough=.743,sheen=.146,metal=0,scale=4.9,height=.041,grain=(1.,1.,1.),wear=.37):
 m,g=shader(n,c0)
 src=nd(g,'Attribute','Rest position',-1549,138);src.attribute_name='RestCM';p=src.outputs['Vector']
 u=nd(g,'VectorMath','Weave angle',-1252,145,{0:p,1:grain});u.operation='MULTIPLY'
 tex=nd(g,'TexNoise','Filaments',-968,221,{0:u.outputs['Vector'],'Scale':scale,'Roughness':.607,'Detail':3.636}).outputs[0]
 wool=nd(g,'ValToRGB','Yarn colour',-692,155,{0:tex},236)
 wool.color_ramp.elements[0].position=.212;wool.color_ramp.elements[0].color=(*rgb(c0),1.)
 wool.color_ramp.elements[1].position=.796;wool.color_ramp.elements[1].color=(*rgb(c1),1.)
 dust=nd(g,'TexNoise','Wear',-987,-218,{0:p,'Scale':.718,'Roughness':.712,'Detail':4.617})
 fibre=nd(g,'MixRGB','Abrasion',-371,165,{0:wear,1:wool.outputs[0],2:dust.outputs[0]});fibre.blend_type='MULTIPLY'
 heel=nd(g,'Bump','Weft relief',-374,-127,{'Strength':.471,'Distance':height,'Height':tex})
 cloth=nd(g,'BsdfPrincipled','Woven finish',-72,211,{'Base Color':fibre.outputs[0],'Roughness':rough,
  'Sheen Weight':sheen,'Metallic':metal,'Normal':heel.outputs[0]},231)
 nd(g,'OutputMaterial','Finish',236,221,{0:cloth.outputs[0]});return m
def filaments(name,codes):
 m,g=shader(name,codes[0])
 h=nd(g,'HairInfo','Individual fibres',-719,197)
 r=nd(g,'ValToRGB','Pigmentation',-424,223,{0:h.outputs['Random']},246)
 ramp=r.color_ramp;ramp.elements[0].color=(*rgb(codes[0]),1.);ramp.elements[1].color=(*rgb(codes[-1]),1.)
 for i,t in enumerate(codes[1:-1]):ramp.elements.new((i+1)/(len(codes)-1)).color=(*rgb(t),1.)
 cuticle=nd(g,'BsdfHairPrincipled','Fibre',-84,222,{'Color':r.outputs[0],'Roughness':.439,'Radial Roughness':.472,'Random Roughness':.119})
 nd(g,'OutputMaterial','Finish',182,188,{0:cuticle.outputs[0]});return m
skin=pbr('Skin | high latitude','c68769',.516,sss=.468,albedo=True,speckle=1.)
ear_skin=pbr('Skin | ear rim','bf795e',.524,sss=.542,speckle=.8)
nostril=pbr('Skin | vestibule','441b19',.792,sss=.038)
mucosa=pbr('Oral | cavity','451715',.489,sss=.079)
tongue_mat=pbr('Oral | tongue','a34948',.439,sss=.332,coat=.133,speckle=.37)
gum_mat=pbr('Oral | gingiva','a1544c',.426,sss=.32,coat=.114)
enamel=pbr('Oral | enamel','e1d8bf',.221,sss=.139,coat=.389)
sclera=pbr('Eye | sclera','efe1d4',.253,sss=.082,coat=.235,albedo=True)
iris=pbr('Eye | irides','704322',.235,coat=.497,albedo=True)
lacrimal=pbr('Eye | lacrimal','bf7862',.382,sss=.25,coat=.371)
hairmat=filaments('Hair | blue black',['100f10','1a1413','2f211c','513829'])
browmat=filaments('Hair | umber',['1f1918','281e1b','33251f','533d33'])
lashmat=pbr('Hair | lashes','32211c',.662,sheen=.131)
shadowmat=pbr('Hair | short stubble','2e211f',.726,sheen=.163)


# --- 02_assets/source/face.py  /  SHA256 e4f3b40c17e733697992462daf47d4238cd4b55ab92a5ae94978b7ea30e68561 ---
# Facial sculpt, with three continuous edge-loop collars for eyes and lips.
skull=fit([
 (-12.32,.264,-5.68,1.746,1.734,2.19),(-12.06,2.316,-4.19,3.887,3.177,2.37),(-11.568,3.571,-3.18,5.813,5.964,2.48),
 (-10.614,4.482,-1.181,8.084,7.74,2.58),(-9.489,5.451,-.364,8.773,8.433,2.634),
 (-8.287,6.134,.17,8.675,9.361,2.659),(-7.022,6.374,.365,8.948,9.714,2.607),
 (-5.681,6.521,.521,9.018,9.722,2.633),(-4.198,6.868,.537,8.94,10.026,2.469),
 (-2.941,7.231,.48,8.896,10.265,2.416),(-1.694,7.347,.439,8.767,10.453,2.537),
 (-.546,7.274,.409,8.591,10.426,2.498),(.671,7.203,.393,8.714,10.614,2.463),
 (1.764,7.274,.489,9.068,10.611,2.494),(3.173,7.434,.693,9.147,10.431,2.512),
 (4.81,7.59,.973,8.911,10.243,2.433),(6.402,7.39,1.207,8.358,9.68,2.39),
 (8.012,6.707,1.417,7.621,8.46,2.316),(9.711,5.46,1.534,5.824,6.88,2.257),
 (10.994,3.672,1.691,4.061,4.552,2.181),(11.621,2.126,1.717,2.034,2.437,2.1),(11.901,.123,1.724,.137,.138,2.0)])
nose_profile=fit([(-5.297,0.,.69),(-4.94,.181,.488),(-4.689,.671,.431),
 (-4.435,1.427,.617),(-4.204,1.851,.841),(-3.991,2.103,.974),(-3.639,2.238,1.062),
 (-3.194,2.211,1.013),(-2.536,1.924,.939),(-1.581,1.54,.89),(-.674,1.386,.847),
 (.119,1.014,.858),(.894,.716,.909),(1.927,.226,.878),(3.163,.0,.881)])
def depth(x,z):
 w,y,front,back,e=skull(z)
 a=np.abs(x);d=a/np.maximum(w,.023)
 p=y-front*np.maximum(0.,1-d**e)**(1./e)
 # Planes of the brow, sockets, cheekbones and temples.
 v=.182*spot(a,z,3.031,.127,1.876,1.051)
 v-=.471*spot(a,z,2.831,1.376-.167*(a-3.19)**2,2.377,.623)
 v-=.354*spot(a,z,4.333,-2.016,1.879,1.196)
 v-=.079*spot(a,z,3.129,-1.014,1.31,.316)
 v+=.331*spot(a,z,5.211,-5.413,1.276,1.695)
 v+=.521*spot(a,z,6.191,.329,.948,2.41)
 v+=.481*spot(a,z,6.343,3.82,1.16,2.684)
 v-=.362*spot(a,z,4.329,-7.83,1.778,1.73)
 v-=.387*spot(a,z,1.531,-6.682,1.948,1.641)
 v-=.229*spot(a,z,1.261,-10.213,1.888,.928)
 v+=.124*spot(a,z,.044,-10.171,.364,.371)
 v+=.167*spot(a,z,.0,-8.259,1.78,.321)
 # Malar trough, outer canthus creases and subtle nasolabial furrow.
 v+=.091*spot(a,z,2.467,-.995-.387*(a-1.843)+.167*(a-2.666)**2,.939,.089)
 v+=.053*spot(a,z,4.856,-.021+.174*(a-4.39),.519,.057)
 v+=.037*spot(a,z,5.051,-.198-.311*(a-4.761),.641,.049)
 v+=.161*spot(a,z,2.373-.372*(z+5.174)-.052*(z+5.174)**2,-5.377,.167,1.354)
 v-=.179*spot(a,z,2.703-.371*(z+5.174),-5.132,.469,1.484)
 v+=.148*spot(a,z,2.613,-6.563,.369,.407)
 v+=.077*spot(a,z,.063,-5.378,.217,.681)
 v-=.099*spot(a,z,.276-.127*(z+5.09),-5.196,.179,.599)
 # Nasal dorsum, domes, cartilage and alar recesses.
 w0,sigma=nose_profile(z)
 v-=w0*gau(x,.028*np.cos(z*1.337),sigma)
 v-=.277*spot(a,z,.294,-3.54,.371,.55)
 v-=.334*spot(a,z,.891,-2.362,.574,1.613)
 v-=1.114*spot(a,z,1.181,-3.966,.586,.581)
 v-=.347*spot(a,z,1.431,-4.189,.284,.294)
 v+=.374*spot(a,z,.919,-4.319-.12*(a-.921),.336,.174)
 v+=.184*spot(a,z,1.711-.193*(z+4.123),-4.034,.113,.661)
 v+=.127*spot(a,z,1.354,-4.557+.342*(a-1.313),.398,.139)
 # A few irregular glabellar and frontalis furrows.
 v+=.083*spot(a,z,.454+.098*(z-2.316),2.059,.091,.674)
 v+=.052*spot(a,z,2.348,3.638+.089*np.cos(2.341*x)-.078*(a-2.14)**2,2.674,.074)
 v+=.044*spot(a,z,2.116,4.457+.122*np.cos(1.527*x)-.047*(a-1.65)**2,2.241,.113)
 return p+v*(1-saturation((d-.814)/.186))
def complexion(x,z):
 a=np.abs(x)
 rosiness=.391*spot(a,z,4.57,-2.49,1.98,1.7)+.561*spot(a,z,1.063,-3.644,1.493,1.169)
 p=blend(col('ca8967'),col('b9614b'),rosiness)
 p=blend(p,col('875c4d'),.389*spot(a,z,2.731,-.626,2.047,1.084))
 shade=saturation((-z-4.823+np.maximum(0.,a-2.3)*.514)/2.561)*(.296+.18*gau(z,-8.71,2.72))
 p=blend(p,col('625551'),shade)
 p=blend(p,col('341618'),.367*spot(a,z,.961,-4.359,.513,.234))
 frost=.081*np.sin(x*23.419+np.sin(z*8.09))*np.sin(z*21.51+x*6.148)
 return p*(1.+frost[...,None])
def expression(x,z,F,J):
 a=np.abs(x)
 dy=F*(.127*spot(a,z,.396+.151*(z-1.873),1.857,.103,.894)-.148*spot(a,z,.952,1.429,.767,.524))
 dy+=J*(.17*gau(a,.0,3.043)*saturation((-z-7.274)/2.084)-.083*spot(a,z,3.077,-4.714,1.067,.97))
 dz=-.819*J*saturation((-z-6.891)/1.501)*(1.-.75*saturation((a-2.28)/4.821))
 dz-=.116*F*spot(a,z,1.471,1.443,1.164,.584)
 return dy,dz
def ocularY(x,z,sg):
 d=sg*x-3.095
 rho=(d/1.593)**2+((z-.024)/1.307)**2
 return -7.267+.297*d-.924*np.sqrt(np.maximum(0.,1.-rho))-.094*spot(d,z,-.017,.019,.481,.497)
def eye_edge(t,sg,B,F):
 sn=np.sin(t);c=np.cos(t)
 x=sg*3.095+1.348*c
 v=.098*c*sg+.002+.016*(1-c*c)
 z=v+np.where(sn>=0,.403*sn*(1-.304*c*sg),.315*sn*(1-.061*c*sg))
 shut=v-.133*(1.-c**2)-.008*np.sign(sn)*np.abs(sn)
 z+=B*(shut-z)+F*np.where(sn>=0,-.151*sn,-.071*sn)
 return x,z
def smile_edge(t,J):
 u=np.cos(t);h=np.sin(t)
 x=u*(2.364-.174*J)
 mid=-6.564+.105*(1.-u*u)-.041*np.cos(6.7*u)-.051*J
 z=mid+np.where(h>0,(.006+.289*J)*h,(.007+.771*J)*h)*(1-.22*u*u)
 return x,z
def ring_data(t,bx,bz,factor,side,B,F,J):
 if side:
  x0,z0=eye_edge(t,side,B,F)
  x=x0+(bx-x0)*factor;z=z0+(bz-z0)*factor
  sn=np.sin(t);u=np.cos(t)*side
  d=depth(x,z);eye=ocularY(x,z,side)
  rho=((x*side-3.095)/1.593)**2+((z-.024)/1.307)**2
  dist=np.sqrt((x-x0)**2+(z-z0)**2)
  cap=gau(dist,.0,.532)*(1-saturation((factor-.559)/.441))
  ridge=.077*gau(dist,.174,.154)+.039*gau(dist,.039,.054)
  crease=np.where(sn>0,.093*gau(dist,.442,.079),.061*gau(dist,.566,.093))*np.abs(sn)**.531
  fold=.118*gau(dist,.701,.336)*np.maximum(sn,0)
  y=d*(1-cap)+eye*cap-ridge+crease-fold
  cover=eye-.034-ridge*.411
  fit=(y+cover-np.sqrt((y-cover)**2+.018))*.5
  y+=((fit-y)*(1.-saturation((rho-.687)/.316))-.047*gau(dist,.237,.192))*(1.-saturation((factor-.726)/.274))
  y+=.031*spot(u,factor,.947,.341,.151,.313)
  c=complexion(x,z)
  c=blend(c,col('9d493c'),.438*gau(factor,.013,.075)+.137*gau(factor,.334,.086))
  c=blend(c,col('623e36'),.233*gau(factor,.322,.066)*np.abs(sn))
 else:
  x0,z0=smile_edge(t,J)
  x=x0+(bx-x0)*factor;z=z0+(bz-z0)*factor
  w=np.abs(np.sin(t));lip=(.416+.584*w**.392)
  f=depth(x,z)
  upper=np.sin(t)>0
  bow=np.where(upper,.061*gau(x,.0,.293)-.056*gau(np.abs(x),.514,.29),.0)
  z-=bow*gau(factor,.246,.147)
  fullness=np.where(upper,.278,.312)
  y=f+.116*gau(factor,.0,.053)-fullness*gau(factor,.139,.157)*lip
  y+=.041*np.sin(x*17.91+np.cos(z*4.11))*gau(factor,.128,.218)*w
  y+=.057*gau(factor,.466,.131)*np.maximum(0.,-np.sin(t))
  edge=.292+.042*np.sin(t)**2+.032*gau(np.abs(x),.573,.271)
  c=blend(complexion(x,z),col('a3574b'),saturation((edge-factor)/.106)*(.747+.163*w))
  c=blend(c,col('491c18'),.826*gau(factor,0,.071))
 dy,dz=expression(x,z,F,J)
 return np.stack((x,y+dy,z+dz),-1),c
def sculpt():
 n=284
 a,z=np.meshgrid(np.arange(n)*tau/n-pi,np.linspace(-12.32,11.901,314))
 w,c,_,b,_=skull(z)
 x=w*np.sin(a);rear=np.cos(a)<0
 y=np.where(rear,c-b*np.cos(a),depth(x,z))
 idx=np.arange(x.size).reshape(x.shape)
 u,h=x.shape;i0=n//2
 rects=[]
 for sign in [-1,1]:
  j0,j1=sorted([i0+sign*5,i0+sign*41])
  q0,q1=[int(np.argmin(abs(z[:,0]-k)))for k in [-1.893,1.854]]
  rects.append((j0,j1,q0,q1,sign))
 rects.append((i0-27,i0+27,int(np.argmin(abs(z[:,0]+8.449))),int(np.argmin(abs(z[:,0]+4.782))),0))
 include=np.ones((u-1,h),dtype=bool)
 for j0,j1,q0,q1,sg in rects:include[q0:q1,j0:j1]=False
 follow=np.roll(idx,-1,axis=1)
 f=np.stack((idx[:-1],follow[:-1],follow[1:],idx[1:]),axis=-1)[include].tolist()
 f.extend([list(idx[0])[::-1],list(idx[-1])])
 configs={'Basis':(0.,0.,0.),'Blink':(1.,0.,0.),'Focus':(0.,1.,0.),'Call':(0.,0.,1.)}
 arrays={name:[]for name in configs};shades=[complexion(x,z).reshape(-1,3)]
 for name,(B,F,J)in configs.items():
  dy,dz=expression(x,z,F,J)
  falloff=saturation(np.cos(a)/.426)
  arrays[name].append(np.stack((x,y+dy*falloff,z+dz*falloff+1.847*saturation(-np.cos(a))*gau(z,-7.186,3.143)),-1).reshape(-1,3))
 count=x.size
 for j0,j1,q0,q1,sg in rects:
  ext=np.concatenate((idx[q0:q1,j1],idx[q1,j1:j0:-1],idx[q1:q0:-1,j0],idx[q0,j0:j1]))
  xx=x.ravel()[ext];zz=z.ravel()[ext];m=len(xx);rows=31 if sg else 24
  theta=np.arctan2((zz-(.016 if sg else -6.556))/(1.861 if sg else 1.771),(xx-3.095*sg)/(2.409 if sg else 3.616))[None,:]
  frac=(np.arange(rows)/rows)[:,None]
  for name,(B,F,J)in configs.items():
   p,c=ring_data(theta,xx[None,:],zz[None,:],frac,sg,B,F,J)
   arrays[name].append(p.reshape(-1,3))
   if name=='Basis':shades.append(c.reshape(-1,3))
  rings=np.vstack((np.arange(count,count+rows*m).reshape(rows,m),ext))
  nxt=np.roll(rings,-1,axis=1)
  f.extend(np.stack((rings[:-1],rings[1:],nxt[1:],nxt[:-1]),-1).reshape(-1,4).tolist())
  count+=rows*m
 used=sorted(set(i for face in f for i in face));mapping={k:i for i,k in enumerate(used)}
 faces=[[mapping[i]for i in face]for face in f]
 final={k:np.concatenate(p)[used]for k,p in arrays.items()}
 neutral=final.pop('Basis')
 h=mesh(cranium,'Face | skin',neutral,faces,skin,EYE,'Head',col=np.concatenate(shades)[used])
 morph(h,final)
 return h,neutral,final
head,head_pts,head_states=sculpt()
surface=BVHTree.FromPolygons([v.co for v in head.data.vertices],[p.vertices[:] for p in head.data.polygons])
def front_y(x,z):
 yy=depth(x,z)
 for k in np.ndindex(np.shape(x)):
  h=surface.ray_cast(V((float(x[k]),-25.,float(z[k]))),Y,31.)[0]
  if h is not None:yy[k]=h.y
 return yy
def details():
 for sg,side in [(1.,'L'),(-1.,'R')]:
  t,r=np.meshgrid(np.arange(44)*tau/44,np.linspace(.016,1.,10))
  x=sg*(.991+.341*r*np.cos(t));z=-4.258-.028*np.cos(t)+.12*r*np.sin(t)
  yy=front_y(x,z)-.016
  patch(cranium,'Nose | vestibule.'+side,np.stack((x,yy,z),-1),nostril,flip=sg>0,origin=EYE,owner='Head')
  # Auricle with integral antihelix, conchal bowl and rolled outer margin.
  t,r=np.meshgrid(np.arange(102)*tau/102,np.linspace(.006,1.,62));a=np.cos(t);b=np.sin(t)
  z=-1.729+3.183*r*b+.113*r*a
  y=.577+1.657*r*a*(1+.137*b)+.473*r*b
  cymba=np.exp(-((a*r+.166)/.411)**2-((b*r-.057)/.389)**2)
  rim=.537*gau(r,.821,.094)*(.921+.123*b)
  anti=.377*gau(r,.544,.119)*(.731+.547*saturation((a+.21)/.53))
  x=sg*(7.297+.617*r*a+.197*r*b+.513*(1.-r*r)-.721*cymba+rim+anti)
  shell=patch(cranium,'Ear | helix.'+side,np.stack((x,y,z),-1),ear_skin,flip=sg>0,origin=EYE,owner='Head')
  hems(shell,.381,.051)
  rounded(cranium,'Ear | tragus.'+side,EYE+V((sg*7.389,-.672,-1.706)),(.482,.471,.746),ear_skin,'Head',25,18)
  rounded(cranium,'Ear | lobe.'+side,EYE+V((sg*7.118,-.018,-3.983)),(.519,.848,.763),ear_skin,'Head',30,21)
  rounded(cranium,'Ear | canal.'+side,EYE+V((sg*7.219,-.054,-1.729)),(.25,.356,.466),nostril,'Head',21,17)
details()


# --- 02_assets/source/vision.py  /  SHA256 7783fb4a3d57663cda522a901a76269a47e599c0b6be7fe52e9c27444c51d027 ---
def line_geometry(P,R,K=5):
 P=np.asarray(P,dtype=np.float64);cnt,length=P.shape[:2]
 t=np.gradient(P,axis=1)
 def norm(v):return v/np.maximum(1.e-8,np.linalg.norm(v,axis=-1,keepdims=True))
 u=norm(np.cross(t,np.asarray((.278,.693,.612))))
 v=norm(np.cross(t,u))
 phase=np.arange(K)[None,None,:,None]*tau/K
 coords=P[:,:,None,:]+np.broadcast_to(np.asarray(R),(cnt,length))[:,:,None,None]*(np.cos(phase)*u[:,:,None,:]+np.sin(phase)*v[:,:,None,:])
 fac=np.arange(cnt*length*K).reshape(cnt,length,K)
 more=np.roll(fac,-1,axis=2)
 fs=np.stack((fac[:,:-1],more[:,:-1],more[:,1:],fac[:,1:]),-1)
 return coords.reshape(-1,3),fs.reshape(-1,4)
def stiff_fibres(co,n,paths,r,mat,k=5):
 p,f=line_geometry(paths['Basis'],r,k)
 o=mesh(co,n,p,f,mat,origin=EYE,owner='Head')
 if len(paths)>1:morph(o,{key:line_geometry(q,r,k)[0]for key,q in paths.items()if key!='Basis'})
 strands_count[n]=len(paths['Basis'])
 return o
def eyes():
 for sg,side in [(1.,'L'),(-1.,'R')]:
  a,t=np.meshgrid(np.arange(121)*tau/121,np.linspace(.001,pi-.001,86))
  x=sg*3.095+1.593*np.sin(t)*np.cos(a)
  z=.024+1.307*np.sin(t)*np.sin(a)
  d=x*sg-3.095
  y=-7.267+.297*d-.924*np.cos(t)-.094*spot(d,z,-.017,.019,.481,.497)*np.maximum(0,np.sign(np.cos(t)))
  envelope=(d/1.399)**2+((z-.0714*d-.011)/.589)**2
  y+=.59*saturation((envelope-.917)/.612)*saturation((np.cos(t)+.37)/.696)
  colr=blend(col('ede1d3'),col('a65c50'),.37*saturation((np.abs(d)-.541)/.894)+.118*gau(z,.391,.256))
  p,f=quads(np.stack((x,y,z),-1),True,True)
  mesh(ocular,'Eye | sclera.'+side,p,f.tolist()+[list(range(121)),list(range(len(p)-121,len(p)))[::-1]],sclera,EYE,'Head',col=colr)
  a,r=np.meshgrid(np.arange(199)*tau/199,np.linspace(.0017,.589,51))
  x=sg*3.095+.041+r*np.cos(a);z=.039+r*np.sin(a)
  y=ocularY(x,z,sg)-.018
  lines=.17*np.sin(a*96+r*17.24)+.11*np.sin(a*53-r*19.12)+.14*np.sin(a*27+r*4.117)
  theta=.47+.219*np.cos(r*7.731)+lines
  color=blend(col('321e14'),col('a16731'),np.clip(theta,0,1))
  color=blend(color,col('1f1816'),saturation((r-.486)/.111))
  color=blend(color,col('0b0d0d'),saturation((.239+.004*np.sin(23*a)-r)/.019))
  iris_ob=patch(ocular,'Eye | iris and pupil.'+side,np.stack((x,y,z),-1),iris,flip=True,origin=EYE,owner='Head',col=color)
  iris_ob.shape_key_add(name='Basis',from_mix=False)
  for name,dx,dz,keys in [
   ('Read meter',.222-.055*sg,-.182,[(1,0.),(84,0.),(89,.621),(95,.918),(101,.971),(107,.996),(112,.874),(115,.0),(156,.0)]),
   ('Sight line',-.203-.024*sg,-.118,[(1,.116),(11,.0),(20,.261),(30,.355),(46,.779),(59,.912),(71,1.),(77,.725),(84,0.),(112,0.),(119,.347),(132,.026),(147,.183),(156,.314)])]:
   target=iris_ob.shape_key_add(name=name,from_mix=False)
   q=np.stack((x+dx,ocularY(x+dx,z+dz,sg)-.019,z+dz),-1)
   target.data.foreach_set('co',np.asarray(q,np.float32).ravel())
   for fr,value in keys:
    target.value=value;target.keyframe_insert('value',frame=fr)
  iris_ob.data.shape_keys.animation_data.action.name='Sight | '+side
  p=EYE+V((sg*1.869,float(ocularY(sg*1.869,-.11,sg))-.069,-.092))
  rounded(ocular,'Eye | tear duct.'+side,p,(.092,.044,.054),lacrimal,'Head',26,19)
  # Each lash rides the actual moving edge of the eyelid.
  for up in [1,-1]:
   count=96 if up>0 else 48
   t=prng.uniform(.346,2.752,(count,1))*up
   vv=np.linspace(0.,1.,6)[None,:];var=prng.uniform(.73,1.24,(count,1))
   lengths=(.432 if up>0 else .193)*np.abs(np.sin(t))**.514*var
   drift=prng.normal(.072*sg,.051,(count,1))
   paths={}
   for key,o,f in [('Basis',0.,0.),('Blink',1.,0.),('Focus',0.,1.)]:
    x,z=eye_edge(t,sg,o,f);y=ocularY(x,z,sg)-.162
    X1=x+(drift+.014*np.cos(t))*vv
    Y1=y-lengths*(vv-.179*vv**2)-.036*np.sin(pi*vv)
    Z1=z+up*.037+lengths*up*(.19*vv+.521*vv**2)-o*.411*lengths*vv
    paths[key]=np.stack((X1,Y1,Z1),-1)
   stiff_fibres(lashes,'Lash | '+('upper'if up>0 else 'lower')+'.'+side,paths,prng.uniform(.0051,.0082,(count,1))*(1.-.929*vv**1.497),lashmat,5)
  n=768
  a=prng.uniform(.019,.973,(n,1));b=prng.uniform(-1.,1.,(n,1))
  w=.369*(1.-a**1.447)
  x=(1.083+4.233*a)*sg
  z=1.261+.297*np.sin(pi*a*1.17)-.124*a*a+.074*sg+w*b
  t=np.linspace(0.,1.,8)[None,:]
  dd=prng.uniform(.337,.864,(n,1))*(1.-a**2*.501)
  xx=x+sg*dd*t*(1.-.64*gau(a,.041,.129))
  zz=z+(.196-.334*a-.182*b+.288*gau(a,.08,.129)+prng.normal(0.,.079,(n,1)))*t-.232*t*t
  yy=front_y(xx,zz)-.009-.099*np.sin(t*2.517)-t*prng.uniform(-.017,.069,(n,1))
  turf(brows,'Brow | guard hairs.'+side,np.stack((xx,yy,zz),-1),prng.uniform(.0051,.0097,(n,1))*(1.-t**1.68*.944),browmat,owner='Brow.'+side)
eyes()


# --- 02_assets/source/voice.py  /  SHA256 1ec286e6de28a8d526d4ff43ef9a444d657f744fbd1f160e201fd56dc15c2927 ---
def tooth(n,pos,size,rot):
 a,b=np.meshgrid(np.arange(28)*tau/28,np.linspace(-pi*.5+.014,pi*.5-.014,21))
 P=np.stack((size[0]*sq(np.cos(a),.63)*sq(np.cos(b),.491),size[1]*sq(np.sin(a),.651)*sq(np.cos(b),.574),size[2]*sq(np.sin(b),.438)),-1)
 v,f=quads(P);f=f.tolist()+[list(range(28))[::-1],list(range(len(v)-28,len(v)))]
 return mesh(oral,n,v,f,enamel,pos,'Head',rot=rot)
def mouth():
 def under(o,d=.754,back=.134):
  delta=np.array([0.,back,-d],np.float32)
  a=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',a.ravel())
  return morph(o,{'Call':a+delta})
 rounded(oral,'Mouth | vault',EYE+V((0.,-7.144,-6.686)),(2.982,.974,1.911),mucosa,'Head',42,26)
 for side in [-1,1]:
  for i,(x,w,h)in enumerate([(.396,.384,.562),(1.099,.311,.489),(1.674,.259,.438),(2.129,.206,.427)]):
   y=-8.373+.129*x*x
   rot=(.05,-.043*side,-side*(-.209*x))
   tooth('Tooth | upper',EYE+V((side*x,y,-6.532+h+.039*x)),(w*1.016,.218,h),rot)
   under(tooth('Tooth | lower',EYE+V((side*x,y+.114,-6.719-.811*h-.017*x)),(w,.173,.811*h),rot),.692,.143)
 for t in [1,-1]:
  g=rounded(oral,'Mouth | gum',EYE+V((0.,-7.697,-6.727+t*1.048)),(2.412,.713,.422),gum_mat,'Head',32,18)
  if t<0:under(g)
 under(rounded(oral,'Mouth | tongue',EYE+V((0.,-7.559,-7.132)),(1.671,.847,.322),tongue_mat,'Head',44,21),.246,-.046)
mouth()


# --- 02_assets/source/vellus.py  /  SHA256 3d579fc5a897636084ede879459ef517d4ccf836f56cfdf7fe007398ba0156f2 ---
def face_hair():
 # Every beard root is sampled on the facial surface. The same skin-area weights carry the root through jaw motion.
 m=15600
 x=prng.uniform(-6.933,6.933,m);a=np.abs(x);z=prng.uniform(-12.116,-1.582,m)
 width=skull(z)[0]
 ceiling=-7.74+.866*(a-1.5)+.226*np.cos(a*1.82)+prng.normal(0.,.291,m)
 chin=((z<ceiling)&((a>2.62)|(z<-7.461+prng.normal(0.,.198,m))))
 upper=(z<(-4.807-.305*a+prng.normal(0.,.090,m)))&(z>-5.924-.134*a)&(a<2.511)
 allowed=(chin|upper)&(a<width*.982)
 light=prng.uniform(0,1,m)>.16
 allowed&=(a>2.53)|light
 allowed|=(z<-7.37-.736*gau(a,1.176,.812)+prng.normal(0.,.141,m))&(a<2.731)&(a<width*.978)&(prng.uniform(0.,1.,m)<.61)
 xx=x[allowed];zz=z[allowed]
 root=[];normal=[];deltas=[]
 for i,j in zip(xx,zz):
  p,n,k,_=surface.ray_cast(V((i,-23.,j)),Y,25.)
  if p is None or n.y>-.031:continue
  face=list(head.data.polygons[k].vertices)
  if len(face)>4:continue
  v=head_pts[face];q=np.array(p)
  weights=1./(np.square(v-q).sum(1)+.0000001);weights/=weights.sum()
  movement=((head_states['Call'][face]-v)*weights[:,None]).sum(0)
  root.append(q);normal.append(n);deltas.append(movement)
 root=np.asarray(root);normal=np.asarray(normal);n=len(root)
 t=np.linspace(0,1,4)[None,:,None]
 phase=prng.uniform(.0,1.,(n,1))
 heavy=gau(root[:,2],-10.68,1.651)[:,None]+gau(root[:,2],-5.584,.773)[:,None]*gau(root[:,0],0.,2.218)[:,None]
 length=prng.uniform(.116,.227,(n,1))*(.848+heavy*.402)
 along=np.column_stack((np.sin(root[:,0]*.411)*.351+prng.normal(0,.123,n),prng.normal(.053,.111,n),prng.normal(-1.,.162,n)))
 P=root[:,None,:]+normal[:,None,:]*(length[:,None,:]*(.782*t-.473*t*t)-.003)+along[:,None,:]*length[:,None,:]*t
 v=prng.uniform(.0059,.0116,(n,1))*(1-.839*t[0,:,0]**1.338)
 stiff_fibres(whiskers,'Beard | cropped',{'Basis':P,'Call':P+np.array(deltas)[:,None,:]},v,shadowmat,4)
face_hair()
def hairline(a):
 c=np.cos(a);t=np.abs(np.sin(a))
 z=5.69-1.918*t*t-.847*gau(t,.732,.155)-.276*np.cos(a*5+.413)
 z+=.164*np.sin(7.11*a+.363)
 z-=3.466*saturation((.543-c)/.339)
 z-=2.531*saturation((.017-c)/.784)
 z+=1.87*gau(c,-.063,.176)
 return z
def cap_pos(a,z,h):
 w,y,d,b,e=skull(z);t=np.sin(a);q=np.cos(a);xx=w*t
 yy=np.where(q>0,depth(xx,z),y-b*q)
 yy+=.026*np.sin(a*3.1+z*.667)
 norm=saturation((z-6.)/5.517)
 zz=z+1.847*saturation(-q)*gau(z,-7.186,3.143)
 return np.stack((xx+h*t*(1.-.747*norm),yy-h*q*(1.-.746*norm),zz+h*norm),-1)
def mop():
 m=textile('Hair | dark foundation','181011','34231d',.713,.217,0.,6.81,.026)
 a,u=np.meshgrid(np.arange(183)*tau/183,np.linspace(.013,1.,68))
 z=hairline(a)+(11.9-hairline(a))*u
 patch(crop,'Hair | undercoat',cap_pos(a,z,.123),m,origin=EYE,owner='Head')
 n=21817
 alpha=prng.uniform(-pi,pi,(n,1));u=prng.uniform(.0,1.,(n,1))
 z0=hairline(alpha)+(11.71-hairline(alpha))*u
 rt=cap_pos(alpha,z0,.001)
 t=np.linspace(0.,1.,8)[None,:]
 sw=prng.normal(.254,.069,(n,1))
 crown=saturation((z0-4.12)/4.733)
 motion=prng.uniform(1.461,3.211,(n,1))
 ang=alpha+t*sw*(.567+1.44*crown)
 z=z0-motion*t*(.823-.342*np.sin(alpha)+.197*np.sin(2*alpha))
 dr=.026+(.243+.338*crown)*np.sin(t*2.718)+prng.uniform(-.049,.059,(n,1))*t
 P=cap_pos(ang,z,dr);P[:,0]=rt[:,0]
 P+=prng.normal(0.,.022,P.shape)*t[:,:,None]
 radius=prng.uniform(.005,.0088,(n,1))*(1-.899*t**1.636)
 turf(crop,'Hair | winter crop',P,radius,hairmat)
 for sg in [1.,-1.]:
  n1=1211
  a=prng.uniform(1.232,1.449,(n1,1))*sg
  z0=prng.uniform(-1.861,1.679,(n1,1))
  v=prng.uniform(.421,1.184,(n1,1))
  P=cap_pos(a+sg*.046*t,z0-v*t,.014+.137*np.sin(t*2.79))
  turf(crop,'Hair | temple',P,prng.uniform(.0042,.009,(n1,1))*(1.-.87*t**1.331),hairmat)
mop()


# --- 02_assets/source/arctic.py  /  SHA256 d0435c6d0dc9467f981433e3bd80dfc5e685dfbacac057e0e1548eebe33263de ---
oxide=textile('Shell | carmine nylon','801129','b92631',.481,.126,0.,3.96,.027)
rose=textile('Shell | red ripstop','9d1d28','d53837',.514,.151,0.,5.131,.022)
ink=textile('Shell | ice slate','112536','263c50',.643,.143,0.,5.621,.042)
padded=textile('Insulation | coal','10181d','2d393d',.734,.258,0.,6.116,.037)
ice=textile('Tape | candle white','8aafa9','e2ebd2',.359,.192,.273,8.271,.012)
teal=textile('Shell | meltwater','157074','31aaa1',.517,.083,0.,5.147,.032)
twill=textile('Webbing | graphite','151c23','4b5051',.69,.126,0.,7.45,.028,(1,1,2.3))
gum=textile('Rubber | frostproof','161e20','313337',.587,.015,0.,4.77,.051)
umber=textile('Leather | dark buff','542e20','8e5035',.542,.078,0.,4.71,.047)
oat=textile('Leather | tan palm','a27643','d2a36a',.564,.062,0.,4.147,.041)
hi=textile('Safety | signal orange','d95518','f68d2c',.519,.107,0.,5.211,.031)
steel=pbr('Metal | titanium','97a6ad',.341,.841)
carbon=pbr('Metal | anodized','18232a',.389,.691)
brass=pbr('Metal | ferrules','c0985a',.381,.768)
silk=pbr('Thread | garnet','5c1621',.772,sheen=.233)
flax=pbr('Thread | ivory','c7c0a4',.71,sheen=.289)
furbase=textile('Fleece | deep','827764','b8ab8e',.819,.32,0.,6.17,.059)
frost=filaments('Fur | Arctic grey',['473e32','94846b','c1af91','e7ddbd','fcf5e4'])
rime=filaments('Fur | frost tips',['847661','bcb19b','e4dccb','fffcf4'])
def brim(a,extra=.0):
 sn=np.sin(a);cs=np.cos(a);low=np.maximum(-sn,0.)
 x=(11.953+extra+.516*low)*cs
 y=-6.078-3.837*sn*sn-2.218*low**2+.416*np.sin(4*a+.31)
 z=-.538+(15.672+extra)*sn-.52*low+.212*np.cos(3*a+.583)
 return np.stack((x,y,z),-1)
def windhood():
 a,t=np.meshgrid(np.arange(138)*tau/138,np.linspace(.004,1.,62))
 def shell(extra):
  sn=np.sin(a);cs=np.cos(a)
  end=brim(a,extra)
  r=np.sin(t*1.367)+.371*np.sin(pi*t)**2
  r+=.0199*t+.012*np.sin(19*a+.216*np.sin(13.*t))*t+.014*np.cos(12.14*t+4*np.sin(a*5))*t
  x=end[:,:,0]*r;z=end[:,:,2]*r
  y=15.679+extra+(end[:,:,1]-15.679-extra)*t**1.669
  y+=.123*np.sin(17*a+4.51*np.sin(5.*t))*t
  return np.stack((x,y,z),-1)
 o=patch(hood,'Hood | wind barrier',shell(.18),oxide,origin=EYE,owner='Head');hems(o,.279,.093)
 o=patch(hood,'Hood | lining',shell(-.167),padded,flip=True,origin=EYE,owner='Head')
 hems(o,.138)
 for i in [-1,1]:
  path=[]
  for t1 in np.linspace(0.,1.,35):
   k=int(t1*(len(t)-1));h=(27 if i>0 else 42)
   path.append(V(shell(.377)[k,h]))
  rope(hood,'Hood | crown piping',path,.133,ink,'Head',9,2,EYE)
 def furry(a,b,d=0.):
  taper=.431+.569*saturation((np.sin(a)+.834)/.538)
  radius=1.944*taper+d
  radial=np.stack((np.cos(a),np.zeros_like(a),np.sin(a)),-1)
  front=np.stack((np.zeros_like(a),-np.ones_like(a),np.zeros_like(a)),-1)
  return brim(a)+radius[...,None]*(radial*np.cos(b)[...,None]+front*np.sin(b)[...,None])
 extent=.903
 a,b=np.meshgrid(np.linspace(-extent,pi+extent,172),np.linspace(-.74,5.5431,36))
 patch(hood,'Hood | fur bolster',furry(a,b,.0),furbase,loop=False,origin=EYE,owner='Head')
 for k,(count,mat,lenmin,lenmax) in enumerate([(17811,frost,.679,1.437),(12461,rime,.915,1.773),(2689,frost,1.993,3.062)]):
  angle=prng.uniform(-extent,pi+extent,(count,1));phase=prng.uniform(-.487,3.609,(count,1))
  t=np.linspace(0.,1.,7)[None,:]
  v=prng.uniform(lenmin,lenmax,(count,1))*(.551+.449*saturation((np.sin(angle)+.882)/.412))
  clump=np.floor(angle*18.721)/18.721
  bend=.428*np.sin(clump*14.41+phase*1.109)
  ta=angle+(.044*bend+.027*np.sin(angle*13.8)-.033*np.cos(angle)+prng.normal(0.,.022,(count,1)))*t
  pb=phase+t*(.333*np.sin(12*angle+phase*.771)+prng.normal(.0,.221,(count,1)))
  q=furry(ta,pb,v*(1.246*t-.346*t*t)-.043)
  q[:,:,2]-=(.182+.16*k)*t*t
  q+=prng.normal(0.,.035,q.shape)*t[:,:,None]
  rad=prng.uniform(.007,.016,(count,1))*(1-.927*t**1.59)
  turf(hood,'Hood | fibres.'+str(k),q,rad,mat)
windhood()
def optic():
 glass=pbr('Goggle | polarised mirror','146c87',.173,.687,coat=.447,albedo=True)
 def g(u,t,off=.0):
  h=np.abs(u)
  theta=1.094*u
  cut=.556*h**6
  lower=3.326+1.337*gau(u,0,.166)+.035*np.cos(5*u)+cut
  upper=9.597-.784*u*u-.096*np.cos(4.311*u)-cut
  z=lower+(upper-lower)*t
  x=(9.611+off)*np.sin(theta);y=-(10.712+off)*np.cos(theta)-.642
  return np.stack((x,y,z),-1)
 for i,(us,low,high,o,d,m,n)in enumerate([(1.,0.,1.,-.167,.737,gum,'foam'),(.984,.028,.972,.081,.566,teal,'frame'),
   (.926,.081,.935,.291,.431,carbon,'gasket'),(.896,.11,.907,.519,.151,glass,'visor')]):
  u,t=np.meshgrid(np.linspace(-us,us,74),np.linspace(low,high,19))
  pos=g(u,t,o)
  colors=None
  if m==glass:
   line=blend(col('c9944a'),col('128392'),saturation((t-.122)/.292))
   colors=blend(line,col('103365'),saturation((t-.329)/.488))
  ob=patch(goggles,'Goggle | '+n,pos,m,loop=False,origin=EYE,owner='Head',col=colors)
  hems(ob,d,min(.089,d*.331))
 for j in [-1,1]:
  for k in range(5):
   p=V(g(j*(.272+k*.093),.948,.53));a=j*(.272+k*.093)*1.094
   box(goggles,'Goggle | vent',EYE+p,(.546,.163,.195),gum,'Head',.062,(0.,.049*j,a))
  p=V(g(j*.972,.53,.141));a=j*1.202
  box(goggles,'Goggle | hinge',EYE+p,(1.749,.987,3.513),carbon,'Head',.237,(0,0,a))
  disk(goggles,'Goggle | nut',EYE+p+V((j*.536,-.291,0.)),V((j*.93,-.348,0.)),.546,.391,steel,'Head',.071,6)
  # Elastic straps disappear under the storm hood.
  a,u=np.meshgrid(np.linspace(1.03,pi,79)*j,np.linspace(0.,1.,14))
  x=9.494*np.sin(a);y=.262-11.21*np.cos(a);z=3.773+u*3.971-1.727*np.sin(a*j-.63)
  P=np.stack((x,y,z),-1)
  hems(patch(goggles,'Goggle | strap',P,twill,loop=False,flip=j<0,origin=EYE,owner='Head'),.228,.083)
optic()


# --- 02_assets/source/parka.py  /  SHA256 b5edf20acda9f141e15766fff706a1193d14f000c6e8a425881659aec878d390 ---
def rail(co,name,pts,rx,ry,bias,mat,owner,n=32,steps=5,shaper=None,seal=True):
 p=[V(a)for a in pts]
 def at(t,a,h=0):
  c=sample(p,t)
  axis=(sample(p,t+.00013)-sample(p,t-.00013)).normalized()
  guide=bias(t)if callable(bias)else V(bias)
  u=guide.cross(axis).normalized();v=axis.cross(u).normalized()
  w=sample(rx,t);d=sample(ry,t)
  dh=shaper(t,a)if shaper else .0
  return c+u*cos(a)*(w+dh+h)+v*sin(a)*(d+dh+h)
 xyz=[[at(t,tau*j/n)for j in range(n)]for t in np.linspace(0.,1.,(len(p)-1)*steps+1)]
 q,f=quads(xyz)
 if seal:f=f.tolist()+[list(range(n))[::-1],list(range(len(q)-n,len(q)))]
 return mesh(co,name,q,f,mat,owner=owner),at
def jacketweight(p):
 if p.z>99.:return along_coat(p)
 k=.644*smooth((98.92-p.z)/11.317)*(.681+.319*smooth((-p.y-1.)/11.573))
 side=smooth((p.x+8.762)/17.524)
 return {'Pelvis':1.-k,'Thigh.L':k*side,'Thigh.R':k*(1.-side)}
def jacket():
 # Neck tube and high fleece-lined collar.
 throat=fit([(139.,10.499,10.437),(145.,8.166,8.441),(153.,6.946,7.839),(161.6,6.578,6.919)])
 a,z=np.meshgrid(np.arange(98)*tau/98,np.linspace(139.,161.56,42))
 w,d=throat(z)
 patch(cranium,'Neck | column',np.stack((w*np.sin(a),.991-d*np.cos(a),z),-1),ear_skin,owner=along_back)
 a,z=np.meshgrid(np.arange(149)*tau/149,np.linspace(141.,157.33,66))
 collar=fit([(141.,15.712,12.887),(148.,13.349,11.726),(151.369,12.014,11.124),(155.,10.669,10.082),(157.33,9.731,9.831)])
 w,d=collar(z)
 r=.439*np.sin(2.011*z+1.416*np.cos(3.942*a))+.177*np.sin(4.637*z+.67*np.cos(a*9))
 p=np.stack(((w+r)*np.sin(a),.447-(d+r)*np.cos(a),z-2.231*np.cos(a)+.53*np.sin(a*3.178)),-1)
 hems(patch(coat,'Cowl | balaclava',p,padded,owner=along_back),.338,.089)
 # Loft the coat and add the horizontal, down-filled baffles.
 cut=fit([(85.83,23.651,17.712,2.544),(88.91,24.772,18.115,2.585),(95.01,24.127,17.481,2.47),
   (105.611,22.729,16.712,2.436),(113.174,22.356,16.014,2.531),(120.111,22.49,16.239,2.563),
   (128.413,23.476,16.697,2.563),(135.462,24.383,16.364,2.466),(141.313,24.476,15.578,2.413),
   (145.975,23.783,14.361,2.218),(149.442,19.021,12.773,2.119),(151.217,15.813,12.214,2.047),
   (154.41,12.316,11.334,2.263),(157.81,12.538,11.743,2.319)])
 levels=[86.173,94.789,103.796,113.091,122.811,132.883,143.182,150.891]
 def body(z,a,h=.0):
  w,d,e=cut(z);sn=np.sin(a);cs=np.cos(a)
  tension=.237*np.sin(a*8.0+z*.227)+.111*np.sin(a*17.-.231*z)+.141*np.sin(a*11.0+z*.041)
  tension+=.361*np.sin(21.113*a+z*.163)*gau(z,112.017,9.032)
  tension+=.454*np.cos(15.971*a+z*.33)*gau(z,144.531,4.713)
  arc=.774*np.sin(a*2.131+.246)+.291*np.sin(a*5.76-.836)+.259*np.sin(z*.273+3*a)
  for k,v in enumerate(levels):
   crease=z-v+.419*np.sin(a*5.046+k*.329)
   tension-=(.834+.122*np.cos(a*6))*gau(crease,0.,.643)+.412*gau(crease,0.,1.933)
  for z0,dy,dt,w0,h0 in [(136.731,3.513,2.14,.811,1.007),(125.86,-4.776,.981,.937,.883),
        (117.447,3.07,.51,.852,.678),(111.213,-2.12,3.881,1.063,.836),(95.781,-2.12,4.111,1.039,.918)]:
   cre=z-z0+dy*sn+dt*np.abs(sn)+.678*np.sin(a*5.28+z0)
   tension+=h0*(.731*gau(cre,-.621,w0)-.519*gau(cre,.496,w0*.611))*gau(abs(sn),.91,.318)
  tension*=.607+.393*saturation((abs(sn)-.07)/.27)
  lift=arc+.33*sn+5.227*gau(sn,0,.321)*saturation((-z+103.)/17.073)*saturation(cs)
  lift-=3.529*cs*saturation((z-144.)/12.4)
  x=(w+tension+h)*sq(sn,2./e)
  y=.572-(d+tension+h)*sq(cs,2./e)
  return np.stack((x,y,z+lift),-1)
 def panel(title,b,t,u,v,h,mat,rows,cols,d=.155,fx=None):
  A,T=np.meshgrid(np.linspace(0.,1.,cols),np.linspace(0.,1.,rows))
  a=u+(v-u)*A;z=b+(t-b)*T
  p=body(z,a,h)if fx is None else fx(z,a,A,T,h)
  ob=patch(coat,'Parka | '+title,p,mat,loop=False,flip=u>v,owner=jacketweight)
  hems(ob,d,d*.237)
  # When the hip folds inward, very small bevel edges can coincide at float precision.
  # Merge connected vertices only. The tolerance is 0.0004 millimetres.
  if title in ('down shell','storm skirt','insulated pouch'):
   w=ob.modifiers.new('Clean folded edges','WELD');w.mode='CONNECTED';w.merge_threshold=.00004
  return ob
 def seam(title,b,t,u,v,h,r,m,num=91):
  a=np.linspace(u,v,num);z=np.linspace(b,t,num)
  return rope(coat,'Parka | '+title,body(z,a,h),r,m,jacketweight,7,1)
 panel('down shell',85.839,157.797,0.,tau,.0,oxide,185,144,.277)
 panel('storm skirt',85.918,90.412,0.,tau,.238,ink,19,145)
 panel('shoulder mantle',132.501,150.43,0.,tau,.269,rose,66,149)
 panel('thermal neck',149.666,157.613,0.,tau,.456,ink,33,152,.259)
 panel('reflector',134.14,135.831,0.,tau,.534,ice,11,147)
 for z in levels[1:-1]:seam('quilt seam',z,z,0.,tau,.193 if z<132. else .443,.071,silk,148)
 # Full-length central water seal with a double runner and small fasteners.
 panel('storm flap',86.54,157.281,-.068,.071,.68,ink,172,13,.28)
 panel('zip tape',86.58,156.947,-.009,.01,.931,carbon,164,4,.171)
 for sg in [1.,-1.]:
  seam('stitch',87.613,156.982,sg*.053,sg*.053,.854,.052,flax,151)
  seam('zip teeth',87.613,156.982,sg*.014,sg*.014,1.032,.112,steel,161)
 for z in [90.855,147.971]:
  p=V(body(z,.0,1.31))
  box(coat,'Parka | pull',p,(1.141,.567,1.696),carbon,jacketweight,.189)
  hoop(coat,'Parka | pull ring',p-Y*.463-Z*.793,Y,.514,.127,steel,jacketweight)
  rope(coat,'Parka | rubber grip',[p-Y*.444-Z*1.34,p-Y*.514-Z*1.93,p-Y*.637-Z*2.861],.25,hi,jacketweight)
 for sg in [1,-1]:
  for high in [True,False]:
   b,t=(115.196,131.642)if high else (91.291,106.14)
   amin,amax=(.172,.675) if high else (.248,.948)
   def pocket(z,a,x,f,h):
    edge=.312*np.cos(tau*x)+.277*f*f
    up=.814*np.sin(pi*x)**.451*np.sin(pi*f)**.571
    return body(z+.341*x+.421*np.abs(x-.5)*2*(1.-f)**3,a,h+.613-edge+up)
   panel('insulated pouch',b,t,sg*amin,sg*amax,.281,rose,48,27,.196,pocket)
   def flap(z,a,x,q,h):
    return body(z+.521*x+.31*np.abs(2*x-1)**4,a,h+1.423-.744*q-.277*(2*x-1)**2)
   panel('fold over',t-3.673,t+.418,sg*amin,sg*amax,1.013,ink if high else oxide,22,28,.244,flap)
   for u in [.228,.772]:
    aa=sg*(amin+u*(amax-amin));n=V((sin(aa),-cos(aa),.037)).normalized()
    point=V(flap(t-2.012,aa,u,.413,1.148))
    disk(coat,'Parka | pocket stud',point,n,.477,.516,carbon,jacketweight,.064,18)
    disk(coat,'Parka | reflector rivet',point+n*.286,n,.281,.121,steel,jacketweight,.039,18)
   panel('reinforcement',b+.623,b+1.311,sg*amin,sg*amax,1.673,ink,4,23,.116)
 return body
coat_pos=jacket()
def sleeves():
 for side,d in pivots.items():
  sign=1 if side=='L'else -1;out=sign*X
  A0=d['shoulder'];B=d['elbow'];C=d['wrist']
  u=(B-A0).normalized();q=(C-B).normalized()
  points=[A0-u*4.111-out*2.13,A0-u*3.117-out*.689,A0-u*1.611,A0+u*.737,
    A0+u*4.869,A0+u*8.631,A0+u*13.051,A0+u*17.479,B-u*9.342,B-u*5.117,
    B-u*2.224+q*.543,B+(q-u)*.71,B+q*3.896,B+q*7.309,B+q*11.187,B+q*14.831,
    C-q*8.747,C-q*5.227,C-q*2.814,C-q*.362]
  points=[p-(out*2.418+Z*3.374)*(1.-smooth(i/6.464))for i,p in enumerate(points)]
  r=[2.918,6.214,8.377,9.478,9.344,9.151,8.937,8.672,8.361,7.972,7.886,7.789,8.251,8.274,8.118,7.493,6.934,6.713,5.997,5.231]
  d0=[.984*v for v in r]
  def wrinkle(t,a):
   h=.214*sin(7*a+.391*t)+.122*cos(11*a-4*t)
   for k in (.217,.323,.467,.638,.751,.878):
    h-=.866*exp(-((t-k+.008*sin(a*3.0+t*7))/.013)**2)
   h+=.413*sin(t*147.+2.*sin(a*3)+sign*.217)*exp(-((t-.558)/.138)**2)
   h+=.271*sin(t*166.+1.97*sin(a*5))*exp(-((t-.893)/.073)**2)
   return h
  wt=lambda p,k=side:along_arm(p,k)
  o,surf=rail(coat,'Sleeve | insulated.'+side,points,r,d0,out,oxide,wt,55,8,wrinkle)
  def band(n,a,b,k,mat,res=12):
   p=[[surf(t,angle*tau/55,k)for angle in range(55)]for t in np.linspace(a,b,res)]
   return hems(patch(coat,'Sleeve | '+n+'.'+side,p,mat,owner=wt),.135,.048)
  band('shoulder',.012,.281,.273,rose,45)
  band('upper tape',.252,.273,.467,ice,9)
  band('storm guard',.673,.9,.338,ink,47)
  band('forearm tape',.713,.741,.514,ice)
  band('elastic',.918,.997,.251,padded,23)
  for t,h in [(.279,.389),(.672,.421),(.751,.487),(.889,.537),(.935,.419)]:
   rope(coat,'Sleeve | contrast seam.'+side,[surf(t,a,h)for a in np.linspace(0.,tau,63)],.083,silk if t<.5 else teal,wt,8,1)
sleeves()


# --- 02_assets/source/mittens.py  /  SHA256 f8731109adf1d1ac0e5b1ea1acc0a66d3de185401cb11d6e4d24f5797d0307e1 ---
def gloves():
 def finger(side,i,path,r,guide):
  n=['Thumb','Index','Middle','Ring','Small'][i]
  keys=[n+'.'+str(j)+'.'+side for j in [1,2,3]]
  parent='Hand.'+side
  for j,key in enumerate(keys):
   bone(key,path[2*j],path[2*j+2],keys[j-1]if j else parent,'Digits.'+side,True,guide)
  def weight(p):
   best=1e6;param=0.
   for j,no in enumerate(path[:-1]):
    axis=path[j+1]-no;t=unit((p-no).dot(axis)/axis.length_squared)
    dist=(p-no-axis*t).length_squared
    if dist<best:best=dist;param=t+j
   if param<1.:return two(parent,keys[0],smooth(param))
   if param<3.:return two(keys[0],keys[1],smooth((param-1.443)/1.114))
   return two(keys[1],keys[2],smooth((param-3.443)/1.114))
  def crease(t,a):
   h=.061*sin(6*a+3*t+i)+.029*sin(3*a+4.261*t)
   for q in [.314,.646]:h-=.073*exp(-((t-q+.023*cos(a))/.029)**2)
   return h*(1.-smooth((t-.814)/.172))
  rr=[r*x for x in [1.127,1.08,1.061,.993,.996,.823,.274]]
  o,fn=rail(hands,'Glove | '+n+'.'+side,path,rr,[q*.964 for q in rr],guide,umber,weight,21,5,crease)
  for k,(a,b)in enumerate([(.097,.281),(.694,.962)]):
   # Split cowhide index and fingertip reinforcement.
   p=[[fn(t,u,.066)for u in np.linspace(pi-1.153,pi+1.153,17)]for t in np.linspace(a,b,9)]
   hems(patch(hands,'Glove | fingertip.'+side,p,oat if k==0 else gum,loop=False,owner=weight),.092,.024)
  rope(hands,'Glove | dart.'+side,[fn(t,pi-.997,.108)for t in np.linspace(.127,.828,25)],.041,flax,weight,6,1)
 for side,j in pivots.items():
  owner='Hand.'+side;L=side=='L';W=j['wrist'];P=j['palm'];d=(P-W).normalized()
  q=(W-j['elbow']).normalized()
  ctrl=[W+q*k for k in [-4.37,-2.314,-.118,.716,2.317,3.627]]
  o,cuff=rail(hands,'Glove | thermal wrist.'+side,ctrl,[5.271,5.514,5.313,5.114,4.672,4.123],
   [5.391,5.541,5.438,5.181,4.648,4.136],X,padded,owner,36,5,lambda t,a:.144*cos(9*a+4.416*t))
  for t,m in [(.151,ink),(.535,gum),(.653,teal),(.865,umber)]:
   rope(hands,'Glove | elastic welt.'+side,[cuff(t,a,.078)for a in np.linspace(0,tau,49)],.186,m,owner,8,1)
  if not L:
   def on(x,y,z):return stick+X*x+Y*y+Z*z
   points=[W-q*1.794,W+q*.534,on(-1.831,5.763,-.816),on(-2.029,4.211,-.36),on(-2.292,2.751,-.079),on(-2.774,.914,.021),on(-2.842,-.497,.058)]
   w=[4.127,3.947,3.711,3.021,2.672,1.995,1.647]
   dep=[3.841,3.918,4.312,4.611,4.83,4.819,4.493]
   _,palm=rail(hands,'Glove | palm.R',points,w,dep,Z,umber,owner,36,6)
   for k in range(4):
    z=3.461-2.293*k
    ext=[.389,.497,.237,-.48][k]
    finger(side,k+1,[on(-2.923,.273,z),on(-2.947,-1.196,z),on(-2.346,-2.324,z),on(-1.326,-2.955,z+.036),
         on(.163,-3.13,z+.127),on(1.436+ext,-2.553,z+.124),on(2.233+ext,-1.366,z+.097)],
         [1.147,1.184,1.128,1.047][k],Z)
   finger(side,0,[on(-.241,4.672,1.727),on(1.392,3.523,2.714),on(2.443,2.317,3.672),on(2.917,.783,4.16),
     on(2.929,-.647,4.491),on(2.414,-1.745,4.741),on(1.451,-2.446,4.767)],1.327,Z)
   p=[[palm(t,u,.114)for u in np.linspace(pi-1.514,pi+1.514,23)]for t in np.linspace(.304,.918,22)]
  else:
   # A relaxed, half-closed left hand leaves the wrist instrument visible.
   u=(X-d*X.dot(d)).normalized();v=u.cross(d).normalized()
   def on(x,y,z):return W+u*x+d*y-v*z
   points=[W-q*1.846,W,on(.0,2.376,0.),on(-.088,4.451,.2),on(.13,6.618,.273),on(.171,8.229,.194),on(.263,9.31,-.193)]
   _,palm=rail(hands,'Glove | palm.L',points,[4.181,4.153,4.229,4.883,5.126,5.137,4.423],
      [4.234,3.971,3.844,3.122,2.758,2.472,1.739],-v,umber,owner,39,5)
   for k in range(4):
    x=-3.146+2.331*k
    scale=[1.03,1.116,.937,.834][k]
    f=.296*(k-1.5)
    finger(side,k+1,[on(x,7.861,.736),on(x,9.483,.772),on(x+f*.44,11.818*scale+.647,-.503),
        on(x+f*.761,12.96*scale+.629,-2.204),on(x+f,13.327*scale+.429,-3.933),
        on(x+f*.925,12.431*scale+.716,-5.223),on(x+f*.738,11.077*scale+.818,-5.921)],
        [1.174,1.207,1.139,1.04][k],u)
   finger(side,0,[on(-2.16,3.383,-.816),on(-3.691,4.244,-1.132),on(-4.916,5.616,-1.772),on(-5.253,7.315,-2.361),
       on(-4.994,8.717,-3.543),on(-4.218,9.121,-4.467),on(-3.363,9.241,-4.873)],1.359,u)
   p=[[palm(t,u,.134)for u in np.linspace(.337,2.8,23)]for t in np.linspace(.384,.947,23)]
   for j,u0 in enumerate([.713,1.146,1.614,2.078,2.436]):
    rope(hands,'Glove | protective rib.'+side,[palm(t,u0,.243)for t in np.linspace(.524,.851,19)],[.058,.167,.203,.137,.064],umber,owner,7,1)
   for t in [.524,.89]:
    rope(hands,'Glove | saddle seam.'+side,[palm(t,v0,.249)for v0 in np.linspace(.427,2.64,31)],.047,flax,owner,7,1)
  hems(patch(hands,'Glove | saddle.'+side,p,oat,loop=False,owner=owner),.146,.048)
gloves()


# --- 02_assets/source/pants.py  /  SHA256 adeba64a3d2e1711ee37d5474e1adc780c88b01c30cd6e2d2b10f7cb89d32fa2 ---
def overalls():
 tex=textile('Trousers | navy','132439','384854',.761,.174,scale=5.913,height=.049)
 scruff=textile('Trousers | reinforced','172025','353d44',.551,.077,scale=6.131,height=.058)
 for side,d in pivots.items():
  sg=1 if side=='L'else -1
  wt=lambda p,key=side:along_leg(p,key)
  h,k,b=d['hip'],d['knee'],d['ankle']
  taper=fit([(12.711,6.231,6.743),(25.35,7.322,8.093),(31.1,7.563,8.913),
    (35.011,8.417,8.939),(38.311,8.923,9.374),(45.279,9.123,9.468),
    (50.941,8.612,10.038),(55.82,9.051,9.931),(65.11,9.717,11.157),
    (74.732,10.463,12.873),(83.836,10.786,13.94),(94.133,10.781,14.667),(102.71,9.973,13.829)])
  def leg(a,z,off=0):
   u=np.clip((z-b.z)/(k.z-b.z),0.,1.)
   v=np.clip((z-k.z)/(h.z-k.z),0.,1.)
   cx=b.x+u*(k.x-b.x)+v*(h.x-k.x)+sg*(.362+.364*gau(z,77.,16.326))
   cy=b.y+u*(k.y-b.y)+v*(h.y-k.y)
   x,y=taper(z)
   sn=np.sin(a);cs=np.cos(a)
   wr=.199*np.sin(9*a+z*.193)+.222*np.cos(5*a-z*.136)+.214*np.cos(11*a+z*.179)
   for i,(base,amplitude,twist,q)in enumerate([(35.36,1.278,-1.97,1.1),(38.29,.83,1.312,1.113),(44.697,.917,2.115,1.314),
      (48.13,.868,-3.717,1.129),(54.2,.689,4.29,1.619),(58.442,.811,-2.972,1.369),
      (69.977,.588,5.17,1.661),(77.536,.824,-2.911,1.198),(84.339,.711,-3.19,1.684)]):
    u=z-base+twist*sn*sg+.913*np.cos(a*3.12+i)+.512*np.cos(a*4.077+sg)
    wr+=amplitude*(gau(u,0.,q)-.646*gau(u,-1.32,q*.644))*(.748+.282*np.sin(a*2.47+i))
   wr*=.31+.69*saturation((z-29.117)/6.741)
   w=wr+off
   xx=cx+(x+w)*sq(sn,.88)
   yy=cy-(y+w)*sq(cs,.817)
   xx=xx+sg*np.maximum(.131-sg*xx,0.)*(1.-saturation((z-72.486)/9.851))
   return np.stack((xx,yy,z+.173*np.sin(5*a+z*.146)),-1)
  a,z=np.meshgrid(np.arange(96)*tau/96,np.linspace(13.,102.631,161))
  hems(patch(legs,'Trousers | '+side,leg(a,z),tex,owner=wt),.134)
  def panel(title,t0,t1,a0,a1,off,m,rows=31,cols=21):
   aa,zz=np.meshgrid(np.linspace(a0,a1,cols),np.linspace(t0,t1,rows))
   p=leg(aa,zz,off)
   obj=hems(patch(legs,'Trousers | '+title+'.'+side,p,m,loop=False,flip=a0>a1,owner=wt),.197,.057)
   if title=='side pocket':
    obj.modifiers[0].thickness=1.288;obj.modifiers[0].offset=-1.
   return obj
  for theta in [1.533,1.613]:
   z=np.linspace(29.366,96.31,131)
   rope(legs,'Trousers | piping.'+side,leg(theta*sg,z,.128),.091,teal if theta>1.6 else padded,wt,7,1)
  panel('knee shield',42.212,58.671,-1.214,1.214,.487,scruff,62,53)
  for z in [43.377,57.374]:
   rope(legs,'Trousers | knee welt.'+side,leg(np.linspace(-1.122,1.122,42),z,.683),.093,ink,wt,8,1)
  for a in [-.879,.879]:
   rope(legs,'Trousers | knee seam.'+side,leg(a,np.linspace(43.377,57.374,61),.622),.071,twill,wt,6,1)
  panel('side pocket',63.173,79.631,.462*sg,1.667*sg,.884,ink)
  panel('pocket flap',75.498,80.127,.448*sg,1.69*sg,1.349,teal,14,22)
  for a in [.705,1.355]:
   n=V((sg*sin(a),-cos(a),.0))
   disk(legs,'Trousers | fastener',V(leg(a*sg,77.416,1.546)),n,.591,.348,carbon,wt,.071,16)
  # Weather-sealed gaiter at the calf. The lower edge overlaps the moulded boot shaft.
  def gaiter(theta,z,offset):
   x=7.544+.069*(z-14.)+.34*np.sin(z*1.361+1.18*np.cos(theta*2.077))+.184*np.sin(theta*9+z*.056)+offset
   return np.stack((b.x+sg*.343+x*np.sin(theta),b.y-(z-10.)*.174-(x+.937)*np.cos(theta),z+.361*np.sin(theta*3.171)),-1)
  for title,v0,v1,m,off,n in [('gaiter',14.637,34.332,ink,.0,42),('cuff',32.321,34.673,gum,.311,10),
         ('reflector',28.994,30.67,ice,.329,11),('welt',16.15,17.49,teal,.214,7)]:
   a,z=np.meshgrid(np.arange(63)*tau/63,np.linspace(v0,v1,n))
   hems(patch(boots,'Gaiter | '+title+'.'+side,gaiter(a,z,off),m,owner=wt),.181,.064)
  z=np.linspace(15.774,34.092,57)
  rope(boots,'Gaiter | zip.'+side,gaiter(.316*sg,z,.421),.233,gum,wt,9,1)
  c=V(gaiter(.316*sg,31.488,.716))
  box(boots,'Gaiter | zip tab',c,(1.26,.513,2.269),hi,wt,.193,(0.,0.,sg*.316))
  # Insulated expedition boot with a vented, toothed midsole.
  axis=Q(Z,.193*sg);turn=axis.to_euler();pivot=V((b.x,b.y,0.))
  def pos(x,y,z):return pivot+axis@V((x,y,z))
  basic=fit([(1.566,6.819,15.743,-7.816),(3.712,6.974,15.847,-7.771),(4.862,6.731,15.614,-7.481),
    (6.337,6.382,15.241,-7.357),(7.633,6.367,14.171,-6.84),(8.811,6.197,12.277,-5.179),
    (10.187,6.057,9.653,-3.182),(12.677,6.246,8.448,-1.921),(15.471,6.297,7.416,-1.004),(19.129,6.677,7.491,-.744)])
  def mount(a,z,r=0.):
   w,h,c=basic(z);sn=np.sin(a);cs=np.cos(a)
   shape=.629+.289*saturation((z-7.28)/7.477)
   y=c-(h+r)*sq(cs,shape)
   x=(w+r)*sq(sn,shape)*(1.-.141*gau(y,-4.,4.72)*(1.-saturation((z-6.44)/8.411)))
   x+=sg*.44*gau(y,-16.813,5.61)
   zz=z+.733*saturation((-y-17.)/6.032)
   return np.stack((b.x+x*cos(turn.z)-y*sin(turn.z),b.y+y*cos(turn.z)+x*sin(turn.z),zz),-1)
  for title,z0,z1,k0,k1,m,r,rows in [('upper',1.571,19.117,0.,tau,gum,.0,36),('sole',1.019,3.011,0.,tau,carbon,.319,8),
    ('midsole',2.581,3.884,0.,tau,hi,.434,6),('welt',3.867,4.39,0.,tau,ink,.254,6),
    ('toe',4.224,8.119,-.983,.983,scruff,.229,12)]:
   a,z=np.meshgrid(np.linspace(k0,k1,72,endpoint=(k0!=0.)),np.linspace(z0,z1,rows))
   q=mount(a,z,r)
   if title=='upper':
    v,f=quads(q);mesh(boots,'Boot | '+title+'.'+side,v,f.tolist()+[list(range(72))[::-1],list(range(len(v)-72,len(v)))],m,owner=wt)
   else:hems(patch(boots,'Boot | '+title+'.'+side,q,m,loop=(k0==0.),owner=wt),.142,.043)
  for y in [-19.724,-16.631,-13.342,-10.151,-6.943,-3.83,-.686,2.498,5.61]:
   for x in [-1,1]:
    ob=box(boots,'Boot | tread.'+side,pos(x*3.071,y,.793+(.429 if y<-18 else 0.)),(5.689,2.132,1.576),gum,wt,.169,(0.,0.,turn.z+.196*x))
  for a in [-1.,1.]:
   q=mount(a,6.116,.593)
   box(boots,'Boot | crampon plate.'+side,V(q),(1.62,11.077,1.248),carbon,wt,.119,turn)
   for j in range(3):
    p=V(q)+axis@Y*(j-1)*4.384
    disk(boots,'Boot | bolt.'+side,p+axis@X*(.816*a),axis@X*a,.474,.317,steel,wt,.059,6)
    pts=[p+axis@V((a*.537,y,z))for y,z in [(-1.353,-.271),(1.246,-.271),(.548,-2.729),(-.662,-6.773)]]
    hems(mesh(boots,'Boot | ice point.'+side,pts,[(0,1,2,3)],steel,owner=wt,smooth=False),.463,.072)
  rope(boots,'Boot | toe bridle.'+side,[V(mount(a,6.511+.713*np.cos(a),.463))for a in np.linspace(-1.091,1.091,39)],.311,carbon,wt,9,1)
  for k,z in enumerate([9.,10.747,12.317,13.717]):
   rope(boots,'Boot | lace.'+side,[V(mount(a,z+a*.681,.396))for a in np.linspace(-.761,.761,29)],.136,teal,wt,8,1)
overalls()


# --- 02_assets/source/ruck.py  /  SHA256 7c0860aaa633e17a6d5594e200a4c7cd53148fa6b380267d4714921139f1fe8c ---
def mountain_pack():
 def body(x,z,b=0.):return V(coat_pos(z,x,b))
 w='Chest'
 # Rigid sled frame under a soft, compressed backpack.
 mid=V((0.,23.472,125.658))
 def bin(title,p,d,m,b=.4):
  return box(pack,'Pack | '+title,mid+V(p),d,m,w,b)
 bin('frame',(0,-6.667,-.219),(30.84,3.453,48.811),carbon,1.327)
 bin('alpine sack',(0.,.844,.717),(36.581,18.814,53.418),ink,6.539)
 bin('storm lid',(0.,.857,24.172),(37.373,19.471,11.911),teal,4.551)
 bin('lower pouch',(0.,7.478,-17.134),(36.152,13.611,14.578),oxide,3.964)
 bin('rear bag',(0,9.771,3.814),(26.419,9.067,26.971),twill,3.467)
 bin('flap',(0,13.691,13.462),(27.733,3.614,7.036),ink,1.267)
 bin('reflector',(0,15.678,12.291),(22.493,.314,1.719),ice,.114)
 for i in [-1,1]:
  bin('compression band',(i*9.871,14.113,-2.289),(3.027,1.318,43.781),gum,.362)
  for z in [-11.667,6.333]:
   bin('adjuster',(i*9.871,14.677,z),(4.217,1.493,4.181),carbon,.387)
   bin('thumb release',(i*9.871,15.463,z),(2.577,.392,2.472),hi,.109)
  cylinder(pack,'Pack | stay',mid+V((17.411*i,-3.917,-23.178)),mid+V((17.411*i,-3.917,24.216)),.674,steel,w,.087,19)
  for z in [-16.17,6.411]:
   bin('side webbing',(17.41*i,1.12,z),(2.521,12.932,3.638),twill,.369)
 # Slim sample cores and a short radio whip are separate editable accessories.
 for i in range(2):
  q=mid+V((19.831,1.914+i*6.933,-1.527))
  for z,r,h,m in [(0.,3.264,35.871,steel),(-16.821,3.614,3.134,ink),(16.874,3.736,4.128,hi),
    (15.23,3.849,.594,carbon),(4.853,3.473,3.793,teal),(-6.127,3.473,2.77,ink)]:
   disk(pack,'Pack | sample tube',q+Z*z,Z,r,h,m,w,.156,31)
 antenna=[mid+V((13.471,-1.67,21.518)),mid+V((14.593,-1.784,32.36)),mid+V((16.579,-1.87,42.39)),mid+V((18.813,-1.921,52.736))]
 rope(pack,'Pack | beacon aerial',antenna,[.884,.648,.374,.241],gum,w,14,6)
 rounded(pack,'Pack | beacon cap',antenna[-1],(.341,.341,.416),hi,w,18,12)
 for _z in [27.717,28.521,29.327,30.142]:disk(pack,'Pack | seal',mid+V((14.341,-1.731,_z)),Z,.914,.482,carbon,w,.041,21)
 # Coiled traverse cord held by two webbing ties.
 for k in range(6):
  center=mid+V((-20.116-.436*k,2.239,-.141))
  curve=[center+V((.613*sin(3*a+.747*k),(5.897+.176*k)*cos(a),16.527*sin(a)+.711*cos(3*a+.78*k)))for a in np.linspace(0,tau,87)]
  rope(pack,'Pack | rope coil',curve,.546,hi if k%2 else oat,w,10,1)
 for dz in [-10.786,10.787]:
  bin('coil tie',(-21.045,2.513,dz),(6.761,13.393,2.537),ink,.733)
 # Waist belt follows the torso below the chest pouches.
 def belt(a,u,h):
  return body(a,108.061+5.872*u+.481*sin(2*a),h+1.294)
 p=[[belt(a,t,0.)for a in np.linspace(0,tau,132,endpoint=False)]for t in np.linspace(0.,1.,14)]
 hems(patch(safety,'Belt | mount',p,twill,owner=along_coat),.637,.151)
 for h in [.083,.913]:
  rope(safety,'Belt | welt',[belt(a,h,.381)for a in np.linspace(0,tau,147)],.113,ink,along_coat,8,1)
 C=belt(.0,.5,.811)
 box(safety,'Belt | buckle',C,(10.616,2.137,5.841),carbon,along_coat,.749)
 box(safety,'Belt | keeper',C-Y*1.09,(7.841,.716,4.04),steel,along_coat,.278)
 for sg in [-1,1]:
  box(safety,'Belt | latch',C-Y*1.411+X*1.941*sg,(3.347,.689,2.961),teal,along_coat,.276)
  # Curved shoulder yoke running from the hip belt over the outer edge of the pocket.
  edge=[]
  for z,a0,e in [(110.361,.696,1.667),(114.621,.753,1.917),(119.361,.793,2.187),(123.963,.799,2.334),
       (128.641,.781,2.374),(132.91,.747,2.774),(137.614,.734,1.843),(142.917,.747,2.584),(146.813,.769,1.81)]:
   a=a0*sg
   edge.append((body(a,z,e),V((.559*sg,-.896,.1))))
  edge+=[(V((15.719*sg,-6.751,149.948)),V((.411*sg,-.611,.787))),
         (V((15.333*sg,-2.218,151.084)),V((.417*sg,-.318,.87))),
         (V((14.776*sg,3.71,151.716)),V((.395*sg,.016,.921))),
         (V((14.21*sg,9.967,150.541)),V((.31*sg,.563,.797))),
         (V((13.338*sg,16.441,148.862)),V((.114*sg,.89,.5)))]
  ps=[p for p,n in edge];ns=[n for p,n in edge]
  for _ in range(2):
   ps=[.531*p+.2345*(ps[i+1]+ps[i-1])-Y*.13 if i in range(1,9)else p for i,p in enumerate(ps)]
  def point(t,u,h):
   c=sample(ps,t);n=sample(ns,t)
   f=(sample(ps,t+.0001)-sample(ps,t-.0001)).normalized();q=f.cross(n).normalized()
   out=q.cross(f).normalized()
   return c+q*(u*(2.413+.812*smooth((t-.287)/.338)))+out*(h-.173*u*u)
  def web(name,t0,t1,u0,u1,h,m,d=.461):
   p=[[point(t,u,h)for u in np.linspace(u0,u1,11)]for t in np.linspace(t0,t1,89)]
   hems(patch(safety,'Harness | '+name,p,m,loop=False,owner=along_coat),d,.096)
  web('shoulder',0.,1.,-1.,1.,0.,ink,.921)
  web('insert',.027,.968,-.677,.677,.583,twill,.178)
  web('stripe',.314,.644,-.153,.153,.72,ice,.113)
  for j in [-1.,1.]:
   rope(safety,'Harness | stitching',[point(t,j*.827,.488)for t in np.linspace(.011,.942,116)],.064,teal,along_coat,7,1)
   cylinder(safety,'Harness | link',point(.147,j*.946,.611),point(.222,j*.946,.611),.263,carbon,along_coat,.052,17)
  for t in [.147,.222]:
   cylinder(safety,'Harness | buckle',point(t,-1.,.617),point(t,1.,.617),.267,steel,along_coat,.066,20)
  for k in [.257,.607]:
   n=V((sg*.621,-.731,.314)).normalized()
   disk(safety,'Harness | swivel',point(k,.0,.837),n,.673,.493,carbon,along_coat,.084,19)
   disk(safety,'Harness | bolt',point(k,.0,1.181),n,.421,.167,brass,along_coat,.062,6)
mountain_pack()


# --- 02_assets/source/sensors.py  /  SHA256 a24f3f5c0fc3ff941cc23afdc58e92156bbaee7a9cf06440e9c0d34e8771aba9 ---
def lance():
 steelblue=pbr('Probe | blue steel','345567',.347,.721)
 led=pbr('Probe | indicator','55ead1',.207,coat=.24,glow=1.723)
 p=stick
 def part(n,z,r,h,m,k=36):
  return disk(instrument,'Lance | '+n,p+Z*z,Z,r,h,m,'Lance',min(h*.217,.114),k)
 part('main carbon shaft',-63.254,1.233,105.261,carbon)
 part('lock tube',-17.421,1.542,20.469,teal)
 part('upper index',-46.143,1.318,38.654,ice)
 part('lower index',-86.422,1.327,42.507,hi)
 part('steel tip',-111.351,1.211,10.973,steel)
 rr=[(.08,-119.514),(.271,-119.422),(1.214,-116.811),(1.321,-115.327)]
 patch(instrument,'Lance | point',[[p+hor(a*tau/24)*radius+Z*z for a in range(24)]for radius,z in rr],steel,owner='Lance')
 for k in range(16):
  z=-29.241-5*k
  part('graduation',z,1.419,.593 if k%2==0 else .337,carbon,24)
 for z in [-11.481,-25.717,-66.431,-106.47]:
  part('coupling',z,1.629,1.968,steelblue)
  for j in [-1,1]:part('knurl',z+.73*j,1.687,.202,steel)
 part('grip',.321,1.681,19.431,gum)
 for z in [-8.361,8.714]:
  part('stopper',z,2.47,1.367,hi)
  part('flange',z-.551,2.623,.391,carbon)
 for z in [-7.28,-6.586,-5.89,5.89,6.58,7.27]:
  hoop(instrument,'Lance | grip rib',p+Z*z,Z,1.671,.124,teal,'Lance',28,8)
 part('sensor stem',11.633,1.478,6.647,steelblue)
 part('collar',13.879,2.714,2.316,carbon)
 part('signal',15.661,2.349,1.529,led)
 part('cap',16.673,2.491,1.102,teal)
 for i in range(6):
  v=hor(i*tau/6)
  disk(instrument,'Lance | cap screw',p+Z*14.117+v*2.747,v,.285,.337,steel,'Lance',.041,6)
 # Sliding depth reference collar above the expendable pointed end.
 part('stop ring',-95.117,4.941,.639,gum)
 part('index ring',-94.63,2.617,1.019,steelblue)
 for i in range(8):
  u=hor(i*tau/8)
  box(instrument,'Lance | rocker',p-Z*95.117+u*3.61,(3.117,.417,.811),teal,'Lance',.091,(0.,0.,i*tau/8))
lance()
def readout():
 d=pivots['L'];forward=(d['wrist']-d['elbow']).normalized()
 n0=V((.236,-.532,.82));up=(n0-forward*n0.dot(forward)).normalized()
 ux=-forward;uy=up.cross(ux).normalized()
 strap=d['wrist']-forward*6.844
 p=strap+up*9.899;bone='Forearm.L'
 sockets=[strap+up*5.95+ux*h*4.309+uy*k*3.576 for k in [-1,1]for h in [-1,1]]
 tilt=radians(39.8)
 ux,up=ux*cos(tilt)+up*sin(tilt),up*cos(tilt)-ux*sin(tilt)
 sockets.extend(p-up*.541+ux*h*4.309+uy*k*3.576 for k in [-1,1]for h in [-1,1])
 bevel(mesh(meter,'Meter | wedge mount',sockets,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],ink,owner=bone,smooth=False),.291,3)
 rot=triad(ux,uy,up).to_euler()
 def xyz(x,y,z):return p+ux*x+uy*y+up*z
 def block(title,q,scale,m,b=.057):return box(meter,'Meter | '+title,xyz(*q),scale,m,bone,b,rot)
 dark=pbr('Monitor | polariser','071719',.246,.133,coat=.38)
 mint=pbr('Monitor | phosphor','8cffe4',.312,glow=2.944)
 amber=pbr('Monitor | amber','ffbd4d',.318,glow=1.338)
 for off in [-2.157,2.157]:
  disk(meter,'Meter | band',strap+forward*off,forward,7.317,2.296,twill,bone,.117,38)
  hoop(meter,'Meter | band rim',strap+forward*(off+.847),forward,7.273,.148,gum,bone)
 block('seat',(0,0,0),(9.919,8.423,1.789),gum,.671)
 block('frame',(0,0,.934),(9.616,8.221,1.06),teal,.424)
 block('bezel',(0,0,1.581),(8.899,7.529,.94),carbon,.349)
 block('screen',(0,-.273,2.082),(7.489,5.58,.186),dark,.093)
 for sg in [-1,1]:
  for v in [-1.,1.]:
   disk(meter,'Meter | captive screw',xyz(sg*3.966,v*3.096,2.089),up,.217,.214,steel,bone,.043,8)
  block('button',(4.761*sg,.131,1.323),(.517,3.627,.643),hi,.162)
 for x,digs in [(-2.813,'g'),(-.948,'abged'),(1.261,'abcdefg')]:
  for a in digs:
   dx,dy,sx,sy={'a':(.0,1.27,1.303,.217),'g':(.0,.0,1.303,.217),'d':(.0,-1.27,1.303,.217),
     'b':(.667,.636,.201,1.08),'c':(.667,-.636,.201,1.08),'e':(-.667,-.636,.201,1.08),'f':(-.667,.636,.201,1.08)}[a]
   block('segment',(x+dx,dy-.09,2.217),(sx,sy,.092),mint,.033)
 hoop(meter,'Meter | degrees',xyz(2.991,.944,2.216),up,.324,.094,mint,bone,18,6)
 for i in range(5):block('scale',(-2.593+.945*i,-2.297,2.234),(.691,.312,.089),teal if i<3 else amber,.029)
 block('status',(-.781,3.064,2.261),(3.919,.403,.21),amber,.079)
 for name,values in [('Probe | indicator',[(1,.216),(51,.216),(72,.57),(78,4.161),(82,.671),(89,3.661),(95,1.817),(156,1.817)]),('Monitor | phosphor',[(1,.047),(73,.093),(81,4.291),(92,2.133),(98,4.716),(112,3.85),(156,2.629)])]:
  source=bpy.data.materials[name].node_tree.nodes['Polar light'].inputs['Emission Strength']
  for fr,v in values:source.default_value=v;source.keyframe_insert('default_value',frame=fr)
  bpy.data.materials[name].node_tree.animation_data.action.name=name+' | live signal'
readout()


# --- 02_assets/source/icefield.py  /  SHA256 7cdfbacb29ded3813da63bae6bbddd545b39052b2a02b5c95dc6c266af0c21e1 ---
def polar_ground():
 powder,g=shader('Snow | wind crust','d7e2e7')
 point=nd(g,'TexCoord','World scale',-1471,266).outputs['Object']
 dir=nd(g,'VectorMath','Wind across the shelf',-1227,162,{0:point,1:(.43,1.22,.83)});dir.operation='MULTIPLY'
 t=nd(g,'TexNoise','Sastrugi',-984,247,{0:dir.outputs[0],'Scale':.0139,'Detail':6.931,'Roughness':.653,'Distortion':.497}).outputs[0]
 crush=nd(g,'TexNoise','Ice crystals',-979,-71,{0:point,'Scale':3.116,'Detail':4.23,'Roughness':.589}).outputs[0]
 color=nd(g,'ValToRGB','Compressed blue',-672,258,{0:t},254)
 color.color_ramp.elements[0].color=(*rgb('759eb9'),1.);color.color_ramp.elements[0].position=.136
 color.color_ramp.elements[1].color=(*rgb('e8f0fa'),1.);color.color_ramp.elements[1].position=.623
 q=nd(g,'Bump','Fine crust',-657,-119,{'Strength':.69,'Distance':.157,'Height':crush})
 p=nd(g,'Bump','Ridges',-386,-68,{'Strength':.591,'Distance':1.131,'Height':t,'Normal':q.outputs[0]})
 shader1=nd(g,'BsdfPrincipled','Snow',-101,266,{'Base Color':color.outputs[0],'Roughness':.703,'Subsurface Weight':.064,'Subsurface Scale':.746,'Normal':p.outputs[0]})
 nd(g,'OutputMaterial','Finish',167,233,{0:shader1.outputs[0]})
 def floor(x,y):
  wind=np.sin(.0179*x+.0664*y+.47*np.sin(x*.089)+.134*np.sin(.184*y))
  r=np.sqrt(x*x+(y+8.417)**2)
  f=1.624*wind+.684*wind**4+.596*np.sin(.17*y-.044*x+1.77*np.cos(.018*x))
  g=9.341*np.sin(.012*x+.0091*y+.819*np.cos(.006*y))+7.986*np.sin(.017*y+.00497*x)+6.221*np.sin(.0014*x+.028*y)
  h=f*saturation((r-49.)/145.)+g*saturation((r-98.)/407.)
  noise=.201*np.sin(.287*y+.037*x+.43*np.cos(.521*x))+.134*np.cos(.126*x+.1813*y)
  flat=.079+noise*.364
  return (flat+h)*(1.-spot(x,y,-29.94,-54.092,4.4,4.4))
 xx=np.linspace(-1,1,221)
 yy=np.linspace(-1,1,197)
 gx=lambda t:171.37*t+2230.*t**5
 x,y=np.meshgrid(gx(xx),gx(yy));z=floor(x,y)
 patch(stage,'Shelf | snow drift',np.stack((x,y,z),-1),powder,loop=False)
 # Hand-keyed snow collar around the lance. The ridge folds up as the point enters the crust.
 a,u=np.meshgrid(np.arange(83)*tau/83,np.linspace(0,1,13))
 r=1.417+6.214*u+.293*np.sin(a*5)+.13*np.cos(11*a)
 x=-29.94+r*np.cos(a);y=-54.092+r*np.sin(a)
 z=floor(x,y)-.221
 p=np.stack((x,y,z),-1)
 k=patch(stage,'Shelf | penetration rim',p,powder,flip=True)
 height=2.34*gau(u,.217,.291)*(.84+.3*np.sin(5*a+1.813)+.24*np.cos(11*a))
 k.shape_key_add(name='Basis',from_mix=False)
 press=k.shape_key_add(name='Pressed',from_mix=False)
 p[:,:,2]+=height
 press.data.foreach_set('co',np.asarray(p,np.float32).ravel())
 for t,v in [(1,0.),(53,0.),(56,.231),(63,.481),(74,1.),(79,.816),(100,.783),(156,.783)]:
  press.value=v;press.keyframe_insert('value',frame=t)
 k.data.shape_keys.animation_data.action.name='Snow | crust displacement'
 # Wind-carved mounds beside the traverse.
 for i in range(23):
  cx=rng.choice([-1.,1.])*rng.uniform(132.,654.);cy=rng.uniform(-192.,818.)
  w=rng.uniform(37.,183.);d=rng.uniform(31.,98.);h=rng.uniform(8.,34.)
  x,y=np.meshgrid(np.linspace(-1.,1.,24),np.linspace(-1.,1.,17))
  ux=x*w+cx;uy=y*d+cy+9.841*np.sin(2.611*x+.716*i)
  z=floor(ux,uy)+h*np.maximum(0.,1.-x*x-y*y)**1.714-1.413
  patch(stage,'Shelf | sastruga',np.stack((ux,uy,z),-1),powder,loop=False)
 return powder,floor
snow,floor_height=polar_ground()
def skyline():
 # Layered cirques. Every horizon is generated as one height field with broad
 # strata and carved ribs that run down the face, rather than repeated assets.
 def glaze(name,shale,snow,blend,tint,bumps):
  m,g=shader(name,shale)
  p=nd(g,'TexCoord','Polar coordinates',-1614,298).outputs['Object']
  mask=nd(g,'VertexColor','Wind deposition',-1619,569);mask.layer_name='Albedo'
  v=nd(g,'VectorMath','Strata frequency',-1368,236,{0:p,1:(.81,1.,1.673)});v.operation='MULTIPLY'
  grain=nd(g,'TexNoise','Rock fall',-1096,240,{0:v.outputs[0],'Scale':.0587,'Detail':6.473,'Roughness':.616,'Distortion':.726})
  paint=nd(g,'MixRGB','Shaded crevices',-817,410,{0:.36,1:mask.outputs[0],2:grain.outputs[0]});paint.blend_type='MULTIPLY'
  q=nd(g,'Bump','Strata',-823,51,{'Height':grain.outputs[0],'Distance':bumps,'Strength':.514})
  surface=nd(g,'BsdfPrincipled','Ice',-519,371,{'Base Color':paint.outputs[0],'Roughness':.792,'Normal':q.outputs[0]})
  haze=nd(g,'Emission','Ice haze',-518,591,{0:(*rgb(tint),1.),1:1.09})
  mix=nd(g,'MixShader','Aerial perspective',-175,446,{0:blend,1:surface.outputs[0],2:haze.outputs[0]})
  nd(g,'OutputMaterial','Surface',83,375,{0:mix.outputs[0]})
  return m
 ar=np.random.default_rng(69325)
 def ridge(u,f,seed):
  q=np.random.default_rng(seed)
  return (np.cos(u*f+q.uniform(-pi,pi))*.56+np.sin(u*f*1.672+q.uniform(-pi,pi))*.286+.193*np.sin(u*f*2.791+q.uniform(-pi,pi))+.137*np.sin(u*f*5.187+q.uniform(-pi,pi)))
 for j,(R,D,H,slope,shade,cap,amount,veil) in enumerate([
  (1407.,661.,241.,.829,'7390ac','e2eaf5',.429,'b5ccdf'),
  (1083.,432.,173.,.962,'52788e','dbeef7',.304,'a8c5dd'),
  (747.,412.,85.,1.343,'397c94','b8e6f4',.171,'94bed8')]):
  m=glaze(['Range | beyond','Range | high basin','Range | glacier front'][j],shade,cap,amount,veil,[4.63,2.514,1.761][j])
  a,v=np.meshgrid(np.linspace(-1.84,1.843,983 if j==2 else 853),np.linspace(-.146,1.,41))
  # The glacial tongue is almost vertical and has a ragged crest.
  if j==2:
   phase=a+.0173*np.sin(a*36.9)+.0341*np.sin(a*6.77)+v*.042
   split=np.abs(ridge(phase,56,31))**.45-.412
   crv=.114*ridge(a,27,382)+.221*split
   peak=1.+.311*ridge(a,6.5,22)+.153*ridge(a,14.39,81)+.141*split
   r=R+D*(.053*ridge(a,6.6,53)+.097*ridge(a,3.,36)+(.241+.057*ridge(a,19,15))*v+.219*np.maximum(v,0.)**6+.294*crv)
   z=H*(v*peak+.17*ridge(phase+.02*v,23.1,15)*v+.069*ridge(phase-.042*v,68.3,113)*v)+ar.normal(0.,1.47,v.shape)
  else:
   phase=a+.042*np.sin(10.*a+1.047*v)+.041*v*np.sin(3.*a+2.81*j)+.014*ridge(a-.13*v,14,68+j)
   # Sharp horns across a broad undulating snowy saddle.
   ridge0=np.abs(ridge(phase,8.1+j*.981,619+j)*.751)**.7
   high=1.143+.382*ridge(phase,4.,75+j)+.34*ridge0-.187*ridge(phase,13.5,999+j)
   peak=high-.481*np.exp(-((phase-.35)/.226)**2)+.132*ridge(phase,42.41,58+j)+.044*ridge(phase,87.,19+j)
   b=1.-np.abs((v-.696)/.696)**1.21
   buttress=(np.abs(ridge(phase-.031*v,19.86,852+j))**.832-.323)
   rough=.154*buttress+.037*ridge(phase-.013*v,98.,619+j)+.066*ridge(a-.027*v,24.,982+j)
   r=R+D*(v+.125*ridge(a,7.1,55+j)+.104*rough+.018*ridge(a+.045*v,42.8,21+j))
   z=H*(b*peak+rough+.126*np.sin(4.*v-1.714+j))+ar.normal(.0,2.517,v.shape)
  x=r*np.sin(a);y=r*np.cos(a)
  P=np.stack((x,y,z),-1)
  norm=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))
  norm/=np.maximum(.0001,np.linalg.norm(norm,axis=-1,keepdims=True))
  particles=ar.normal(.0,.077,v.shape)
  coverage=saturation((norm[:,:,2]+.317*z/H+.11*ridge(phase,23.1,51+j)+particles-(.48 if j==2 else .631))/.552)
  color=blend(col(shade),col(cap),coverage)
  color*=(1.+.263*ridge(phase,43,781+j)+.167*ridge(phase,18.1,651+j)+.081*np.sin(v*26.))[:,:,None]
  color=np.clip(color,.021,1.)
  patch(stage,['Range | west ridge','Range | eastern shoulder','Range | fractured glacier'][j],P,m,loop=False,col=color)
skyline()
# Low-profile survey refuge with guy lines and dual-colour pennants.
def camp():
 amber=pbr('Refuge | ochre canopy','cb6327',.654,sheen=.13)
 slate=pbr('Refuge | indigo piping','253a4e',.623)
 pennant=pbr('Refuge | signal cloth','ea391e',.56,sheen=.111)
 fog=pbr('Refuge | marker stripe','e3d1b1',.822)
 def pole(cx,cy,h,w):
  base=float(floor_height(cx,cy))-.627
  cylinder(stage,'Traverse | snow pole',(cx,cy,base-13),(cx,cy,base+h),1.79,slate)
  for j in range(3):
   p=V((cx,cy,base+h-4-15*j))
   cylinder(stage,'Traverse | high viz',p,p-Z*7.2,1.913,fog)
  a,t=np.meshgrid(np.linspace(.0,1,36),np.linspace(0,1,9))
  def wave(phase):
   arg=9.681*a+.661*t-phase
   x=cx-w*a
   y=cy+w*(.166*a+.096*np.sin(arg)*a+.074*np.cos(.476*arg)*a)
   z=base+h-1.81-w*(.567*t*(1.-a*.234)+.097*a+.064*np.cos(.673*arg)*a+.029*np.cos(1.71*arg)*a)
   return np.stack((x,y,z),-1)
  for k,(dye,n)in enumerate([(pennant,'flag'),(fog,'stripe')]):
   if k:a=.171+.061*a
   ob=patch(stage,'Traverse | '+n,wave(0)-np.array((0.,k*.41,0.)),dye,loop=False)
   hems(ob,.119)
   ob.shape_key_add(name='Basis',from_mix=False)
   phases=[ob.shape_key_add(name='Breeze.%d'%i,from_mix=False)for i in range(1,8)]
   for i,key in enumerate(phases):
    P=wave((i+1)*tau/8)-np.array((0.,k*.41,0.))
    key.data.foreach_set('co',np.asarray(P,np.float32).ravel())
    for t0 in range(0,53):
     key.value=1 if t0%8==i+1 else 0;key.keyframe_insert('value',frame=min(156,1+t0*3))
   ob.data.shape_keys.animation_data.action.name='Pennant | breeze'
   for fc in ob.data.shape_keys.animation_data.action.fcurves:
    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
 for p in [(-67.,339.,168.,52.),(-314.,673.,151.,48.),(653.,528.,188.,46.)]:pole(*p)
 cx=498.;cy=517.;base=float(floor_height(cx,cy))-4.
 def dome(a,b,buf=0):
  a,b=np.broadcast_arrays(a,b)
  r=1+.011*np.cos(8*a)*np.sin(b*4.71)**2
  return np.stack((cx+(135.+buf)*np.sin(a)*np.cos(b)*r,cy-(124.+buf)*np.cos(a)*np.cos(b)*r,base+(148.+buf)*np.sin(b)),-1)
 for lo,hi,ma in [(-.431,.112,slate),(.112,1.257,amber),(1.257,1.566,fog)]:
  patch(stage,'Refuge | fly sheet',dome(*np.meshgrid(np.arange(96)*tau/96,np.linspace(lo,hi,23))),ma)
 for i in range(8):
  a=i*tau/8+.36
  rope(stage,'Refuge | arch',dome(a,np.linspace(-.21,1.56,39),2.23),1.346,slate,sub=1)
  if i==7:continue
  b=V(dome(a,.578,2.2));c=V(dome(a,.0,107.));c.z=float(floor_height(c.x,c.y))-4.
  rope(stage,'Refuge | guy line',[b,(c+b)*.5-Z*5.,c],.394,slate)
 for t0 in [.284,1.096,-1.318,-2.138]:
  a,b=np.meshgrid(np.linspace(t0-.164,t0+.164,18),np.linspace(.417,.583,9))
  patch(stage,'Refuge | port',dome(a,b,2.943),slate,loop=False)
  for offset,m in [(0.,fog),(.046,amber)]:
   rope(stage,'Refuge | rain lip',dome(a[-1],.617+offset,4.561),1.576,m,sub=1)
  for c in [.447,.49,.533,.576]:
   rope(stage,'Refuge | screen',dome(a[-1],c,3.763),.493,steel,sub=1)
 a,b=np.meshgrid(np.linspace(-.692,-.057,42),np.linspace(-.17,.691,23))
 patch(stage,'Refuge | opening',dome(a,b,3.987),slate,loop=False)
 for t in [-.692,-.057]:
  rope(stage,'Refuge | storm flap',dome(t,b[:,0],4.373),1.211,fog,sub=1)
 rope(stage,'Refuge | storm flap',dome(a[-1],.69,4.373),1.211,fog,sub=1)
camp()


# --- 02_assets/source/bind.py  /  SHA256 35167509af2887aa103b38df25846affe7e765f6db1848be9a27e725bd86b090 ---
A=bpy.data.armatures.new('Traverse | skeleton')
rig=place(controls,'RIG | Traverse',A)
def assemble_rig():
 A.display_type='STICK';rig.show_in_front=True
 buckets={k:A.collections.new(k)for k in dict.fromkeys(row[4]for row in plans)}
 for x in bpy.context.selected_objects:x.select_set(False)
 rig.select_set(True);bpy.context.view_layer.objects.active=rig
 bpy.ops.object.mode_set(mode='EDIT')
 for name,p,q,parent,group,deform,roll in plans:
  b=A.edit_bones.new(name);b.head=p;b.tail=q;b.use_deform=deform
  if parent is not None:
   b.parent=A.edit_bones[parent]
   b.use_connect=(b.parent.tail-p).length<.000001
  guide=roll if roll is not None else -Y
  if abs(guide.dot((q-p).normalized()))>.97:guide=X
  b.align_roll(guide)
  buckets[group].assign(b)
 bpy.ops.object.mode_set(mode='POSE')
 for name,p,q,parent,group,deform,roll in plans:
  b=rig.pose.bones[name];b.rotation_mode='XYZ';b.lock_scale=(True,)*3
  b.bone.color.palette='THEME04'if group=='Travel'else 'THEME03'if group=='Face'else 'THEME09'if not deform else 'THEME02'
  if group not in ('Travel','Guides','Face')and name!='Pelvis':b.lock_location=(True,)*3
  if group.startswith('Digits')or name=='Head':
   c=b.constraints.new('LIMIT_ROTATION');c.name='Anatomical range';c.owner_space='LOCAL';c.euler_order='XYZ';c.use_transform_limit=True
   for ax,lim in zip('xyz',(31.,59.,27.)if name=='Head'else (21.,24.,52.)):
    setattr(c,'use_limit_'+ax,True);setattr(c,'min_'+ax,-radians(lim));setattr(c,'max_'+ax,radians(lim))
 bpy.ops.object.mode_set(mode='OBJECT')
 for lower,eff,target,pole in chains:
  b=rig.pose.bones[lower];c=b.constraints.new('IK');c.name='Reach | '+target
  c.target=rig;c.subtarget=target;c.chain_count=2;c.use_stretch=False;c.pole_target=rig;c.pole_subtarget=pole;c.iterations=150
  t=rig.pose.bones[eff].constraints.new('COPY_ROTATION');t.name='Orient | '+target;t.target=rig;t.subtarget=target;t.owner_space='POSE';t.target_space='POSE'
 bpy.context.view_layer.update()
 # Match the IK swivel to the deliberately bent neutral pose.
 for lower,eff,target,pole in chains:
  b=rig.pose.bones[lower];c=b.constraints[0];a=b.bone.parent.head_local;d=b.bone.tail_local;n=(d-a).normalized()
  def flat(v):
   u=v-a;return (u-n*u.dot(n)).normalized()
  def ang():
   u=flat(b.head);v=flat(b.bone.head_local)
   return atan2(n.dot(u.cross(v)),u.dot(v))
  before=ang()
  c.pole_angle=.13;bpy.context.view_layer.update()
  slope=(ang()-before+pi)%tau-pi
  c.pole_angle=before*(-1 if slope>0 else 1);bpy.context.view_layer.update()
  for _ in range(4):
   c.pole_angle+=ang()*(-1 if slope>0 else 1);bpy.context.view_layer.update()
  print('IK',lower,round(degrees(c.pole_angle),3),round((b.head-b.bone.head_local).length,5),round((b.tail-b.bone.tail_local).length,5))
 for name,explain in [('Blink','Close the eyelids together'),('Focus','Narrow the eyes and draw the brows inward'),('Call','Part lips and lower the jaw')]:
  rig[name]=0.
  rig.id_properties_ui(name).update(min=0.,max=1.,soft_min=0.,soft_max=1.,precision=3,description=explain)
 for ob,key in morphs:
  chan=ob.data.shape_keys.key_blocks[key]
  drv=chan.driver_add('value').driver;drv.type='AVERAGE'
  v=drv.variables.new();v.name=key.lower();v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+key+'"]'
 bpy.context.view_layer.update()
 for ob in s.objects:
  if ob.type=='MESH' and any(n.type=='ATTRIBUTE'and n.attribute_name=='RestCM'for m in ob.data.materials for n in m.node_tree.nodes):
   raw=np.empty(3*len(ob.data.vertices),np.float32);ob.data.vertices.foreach_get('co',raw)
   ob.data.attributes.new('RestCM','FLOAT_VECTOR','POINT').data.foreach_set('vector',raw)
 for ob,label in roles.items():
  if ob.type!='MESH':
   before=ob.matrix_world.copy();ob.parent=rig;ob.parent_type='BONE';ob.parent_bone=label;ob.matrix_world=before
   continue
  if isinstance(label,str):
   assert label in A.bones,label
   ob.vertex_groups.new(name=label).add(list(range(len(ob.data.vertices))),1.,'REPLACE')
  else:
   partitions=defaultdict(lambda:defaultdict(list));base=ob.matrix_world.copy()
   for v in ob.data.vertices:
    ws=label(base@v.co)
    quant={n:round(w*2048)for n,w in ws.items()}
    quant[max(quant,key=quant.get)]+=2048-sum(quant.values())
    for n,value in quant.items():
     if value:partitions[n][value].append(v.index)
   for n,bins in partitions.items():
    assert n in A.bones,n
    vg=ob.vertex_groups.new(name=n)
    for q,indices in bins.items():vg.add(indices,q/2048.,'REPLACE')
  mod=ob.modifiers.new('Traverse | skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
  ob.modifiers.move(len(ob.modifiers)-1,0)
 bpy.context.view_layer.update()
assemble_rig()
pb=rig.pose.bones


# --- 02_assets/source/moves.py  /  SHA256 b2b3a9c042e61efd4b751b2878559255829c125c89ac44d003097585fe8b9f58 ---
def animate():
 def key(name,attr,t,val,group=None):
  bone=pb[name];setattr(bone,attr,val);bone.keyframe_insert(attr,frame=t,group=group or name)
 def move(name,t,d):
  key(name,'location',t,A.bones[name].matrix_local.to_3x3().inverted()@V(d))
 def turn(name,t,x,y,z):key(name,'rotation_euler',t,(radians(x),radians(y),radians(z)))
 def scalar(name,t,val):
  rig[name]=float(val);rig.keyframe_insert(data_path='["'+name+'"]',frame=t,group='Expressions')
 # Travelling body, controlled weight transfer, crouch, then recovery.
 # frame, pelvis offsets, axial twist, lower spine, shoulder, neck, local pitch and yaw.
 beats=[
  (1,1.72,18.8,-4.521,-5.3,4.6,5.2,4.1,-1.4,6.1,5.4),
  (8,3.46,16.7,-3.727,-4.8,4.7,4.8,3.6,-.8,7.3,9.2),
  (20,4.814,10.11,-2.57,-.51,5.1,5.9,1.8,.0,8.2,11.8),
  (31,.68,4.32,-4.712,4.81,5.4,5.56,-2.46,1.4,9.3,12.9),
  (39,-1.28,.12,-6.816,6.16,6.11,6.47,-3.32,1.68,10.4,14.1),
  (47,-3.418,-4.28,-5.116,5.47,6.71,7.116,-3.11,.16,9.26,13.18),
  (53,-3.114,-6.91,-6.173,3.81,7.14,7.53,-2.47,.4,7.91,12.66),
  (60,-3.452,-7.24,-8.311,4.12,7.88,8.88,-.14,.671,9.611,12.71),
  (74,-5.73,-8.635,-19.18,6.38,10.48,11.21,2.136,.349,10.14,13.92),
  (80,-5.361,-8.311,-17.27,5.978,9.767,10.243,1.226,.185,8.111,12.71),
  (87,-4.725,-8.287,-17.893,6.321,9.913,10.681,.894,-.17,8.418,9.03),
  (97,-3.337,-8.141,-13.598,3.761,8.568,9.632,-1.931,.782,11.141,12.463),
  (104,-2.877,-7.717,-12.305,1.17,7.938,8.355,-2.236,.548,11.291,13.812),
  (111,-2.54,-7.51,-11.765,.723,7.734,8.124,-1.983,.216,9.46,11.773),
  (123,-2.031,-7.163,-9.973,-1.82,6.127,6.943,-3.997,-3.41,-8.134,-14.136),
  (133,-1.817,-7.532,-9.462,-2.397,5.87,5.831,-4.151,-4.838,-9.086,-14.97),
  (143,-1.743,-7.417,-9.786,-2.547,5.612,5.913,-4.318,-3.217,-6.53,-15.716),
  (156,-1.736,-7.333,-9.891,-2.781,5.678,5.846,-4.396,-3.817,-8.384,-16.81)]
 for f,x,y,z,yaw,low,high,tw,n,h,v in beats:
  move('Pelvis',f,(x,y,z));turn('Pelvis',f,0,yaw,x*.334)
  turn('Spine',f,low,tw*.32,-x*.236)
  turn('Chest',f,high,tw,.416*x)
  turn('Neck',f,n,.176*v,-.112*x)
  turn('Head',f,h,v,-.131*v)
 # No change in a planted target until that foot lifts.
 for side,frames in [('R',[(1,-11.51,32.62,0.,0.),(5,-11.51,32.62,.0,0.),(13,-12.811,26.05,9.169,-11.731),
  (21,-13.24,7.816,15.72,-9.98),(29,-12.361,-13.644,8.947,4.815),(36,-12.285,-20.761,.0,.0),(156,-12.285,-20.761,.0,.0)]),
  ('L',[(1,10.289,8.257,.0,.0),(40,10.289,8.257,.0,.0),(46,11.904,6.128,4.218,-5.33),
  (51,14.234,2.911,2.217,2.92),(56,14.717,1.812,0.,0.),(156,14.717,1.812,0.,0.)])]:
  for f,x,y,lift,tilt in frames:
   a=pivots[side]['ankle']
   move('Foot_CTRL.'+side,f,(x-a.x,y-a.y,lift));turn('Foot_CTRL.'+side,f,tilt,0,0)
 for f,x,y,z,a in [(1,-27.441,-21.761,130.16,-11.92),(8,-28.221,-23.665,132.452,-8.467),
   (20,-29.537,-33.85,135.992,1.377),(31,-29.98,-45.316,132.417,5.709),(40,-30.091,-52.431,126.794,1.621),
   (49,-29.94,-54.092,122.431,.316),(53,-29.94,-54.092,119.514,0.),(60,-29.94,-54.092,117.298,0.),
   (74,-29.94,-54.092,98.813,0.),(80,-29.94,-54.092,100.581,0.),(87,-29.94,-54.092,99.879,0.),
   (101,-29.94,-54.092,103.426,0.),(110,-29.94,-54.092,104.148,0.),(123,-29.94,-54.092,107.525,0.),
   (131,-29.94,-54.092,108.417,0.),(143,-29.94,-54.092,108.13,0.),(156,-29.94,-54.092,107.89,0.)]:
  move('Hand_CTRL.R',f,V((x,y,z))-stick);turn('Hand_CTRL.R',f,a,0,0)
 # The ice lance must keep its world-space XY coordinates while under load.
 drive=fit([(53,119.514),(60,117.298),(74,98.813),(80,100.581),(87,99.879),
    (101,103.426),(110,104.148),(123,107.525),(131,108.417),(143,108.13),(156,107.89)])
 for f in range(53,157):
  move('Hand_CTRL.R',f,V((-29.94,-54.092,float(drive(f)[0])))-stick)
 for f,x,y,z,pitch,twist,roll in [
   (1,21.112,-13.401,107.313,2.,-1.1,-7.),(12,25.511,-14.731,104.189,-.3,3.3,-6.14),
   (27,28.467,-20.322,99.531,-9.313,9.821,-3.621),(43,26.28,-27.113,96.281,-6.612,8.627,-3.1),
   (56,28.46,-32.365,97.174,-4.4,5.481,-9.571),(74,30.727,-44.386,92.75,-3.579,-2.348,-13.42),
   (82,29.376,-45.721,94.217,0.,-6.7,-18.24),(91,23.384,-49.863,104.968,7.471,-14.737,-29.286),
   (102,10.243,-51.416,118.13,13.549,-22.317,-47.638),(110,9.827,-51.148,119.547,14.865,-23.186,-47.013),
   (125,12.029,-48.64,117.92,10.634,-18.263,-43.832),(136,14.673,-47.654,116.011,8.171,-14.368,-38.413),
   (156,16.771,-46.934,114.218,7.276,-12.734,-35.972)]:
  name='Hand_CTRL.L';move(name,f,V((x,y,z))-pivots['L']['wrist']);turn(name,f,pitch,twist,roll)
 for f,x in [(1,0.),(21,0.),(24,.16),(26,1.),(27,.933),(30,0.),(85,0.),(88,1.),(89,.761),(92,0.),
             (109,0.),(112,1.),(113,1.),(116,0.),(146,0.),(149,1.),(150,.71),(153,0.),(156,0.)]:scalar('Blink',f,x)
 for f,x in [(1,.127),(18,.39),(24,0.),(28,0.),(40,.414),(56,.661),(71,.973),(78,.84),(86,0.),(90,0.),
             (101,.512),(109,0.),(115,0.),(125,.16),(136,.281),(145,.168),(148,0.),(153,0.),(156,.13)]:
  scalar('Focus',f,x)
  for side,sign in [('L',1),('R',-1)]:
   move('Brow.'+side,f,(-sign*.167*x,-.021*x,-.193*x));turn('Brow.'+side,f,0.,0.,-sign*3.821*x)
 for f,x in [(1,.0),(61,.02),(71,.223),(79,.092),(92,0.),(116,0.),(121,.071),(126,.592),(130,.296),
    (134,.962),(138,.682),(141,.111),(144,.344),(148,.052),(156,.0)]:scalar('Call',f,x)
 rig.animation_data.action.name='Traverse | sounding the ice'
 for fc in rig.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
 s.frame_set(1)
animate()


# --- 02_assets/source/frost.py  /  SHA256 75a2aa2c128b15b721100d190cf7ead73e205c44fcd2bdf12f0cb5d481e5a064 ---
# A swept veil of fine crystals. Geometry and ordinary animation, no simulator.
def gust():
 crystals=pbr('Shelf | spindrift','d5e9fc',.717,glow=.37)
 rng1=np.random.default_rng(81342)
 for k in range(4):
  n=582
  pts=rng1.uniform((-408.,-99.,0.),(912.,568.,228.),(n,3))
  pts[:,2]**=1.164;pts[:,2]*=.58
  # Larger grains collect at ground level and stay below the face.
  if k==3:pts[:,2]*=.314
  radii=rng1.uniform(.051,.199 if k!=3 else .317,n)**1.118
  radii*=.49+.43*saturation(pts[:,1]/233.)
  if k==3:radii*=1.56
  poly=np.asarray([(-2.81,0.,-.373),(.0,-1.,0.),(1.977,0.,.219),(.0,1.,.0),(.0,.0,.738),(.0,.0,-.781)])
  geom=(pts[:,None,:]+radii[:,None,None]*poly[None,:,:]).reshape(-1,3)
  faces=np.asarray([(i,(i+1)%4,4)for i in range(4)]+[((i+1)%4,i,5)for i in range(4)])
  f=(6*np.arange(n)[:,None,None]+faces[None,:,:]).reshape(-1,3)
  o=mesh(stage,'Air | snow crystals',geom,f,crystals);o.visible_shadow=False
  o.visible_diffuse=False;o.visible_glossy=False
  for i in list(range(1,156,11))+[156]:
   a=(i-1)/155.
   o.location=(-(391.+69.*k)*a+7.3*sin(5.1*a+k),-17.*a+4.*cos(10.3*a+k),-37.2*a+5.14*sin(20.7*a+.871*k))
   o.keyframe_insert('location',frame=i)
  o.animation_data.action.name='Air | drift'
gust()
def breath():
 # Three uneven condensation clouds. The head transform is sampled at emission,
 # then each puff drifts independently. No smoke cache or external volume.
 for j,(fr,life,amount)in enumerate([(122,20,.043),(131,21,.049),(141,15,.028)]):
  m,g=shader('Air | vapour '+str(j+1),'b4cfe3')
  p=nd(g,'TexCoord','Local bounds',-1612,315).outputs['Generated']
  vec=nd(g,'VectorMath','Ellipsoid',-1326,555,{0:p,1:(.5,.5,.5)});vec.operation='DISTANCE'
  rim=nd(g,'MapRange','Edge fade',-1066,563,{0:vec.outputs['Value'],1:.157,2:.495,3:1.,4:0.})
  noise=nd(g,'TexNoise','Turbulence',-1322,191,{0:p,'Scale':3.148+.47*j,'Detail':5.743,'Roughness':.693,'Distortion':.481})
  mist=nd(g,'MapRange','Vapour strands',-1055,257,{0:noise.outputs[0],1:.341,2:.641,3:.0,4:1.})
  density=nd(g,'Math','Broken wisps',-781,467,{0:rim.outputs[0],1:mist.outputs[0]});density.operation='MULTIPLY'
  gain=nd(g,'Math','Extinction',-573,418,{0:density.outputs[0],1:0.});gain.operation='MULTIPLY'
  vol=nd(g,'VolumeScatter','Condensation',-326,427,{'Color':(.841,.913,1.,1.),'Anisotropy':-.17,'Density':gain.outputs[0]})
  nd(g,'OutputMaterial','Volume',-69,421,{'Volume':vol.outputs[0]})
  s.frame_set(fr+1)
  H=pb['Head'].matrix@A.bones['Head'].matrix_local.inverted()
  emit=H@(EYE+V((0.,-9.641,-6.474)))
  forward=H.to_quaternion()@V((0.,-1.,-.071))
  o=rounded(stage,'Air | breath',emit,(1.,1.,1.),m,None,26,14)
  o.display_type='WIRE';o.visible_shadow=False
  socket=gain.inputs[1]
  for u,b in [(0,0.),(.21,.92),(.39,1.),(.624,.571),(.811,.229),(1.,.0)]:
   f=round(fr+u*life)
   o.location=emit+forward*(1.11+21.3*u**.819)-X*(1.+16.537*u**1.39)+Z*(3.179*u+.697*sin(u*tau+.6*j))
   o.scale=(.816+15.47*u,1.471+7.71*u,.747+8.697*u)
   o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
   socket.default_value=amount*b;socket.keyframe_insert('default_value',frame=f)
  o.animation_data.action.name='Air | lift'
  g.animation_data.action.name='Air | fade'
 s.frame_set(1)
breath()


# --- 02_assets/source/lenses.py  /  SHA256 54afe700086e927856b0ca7c1fcbb5f441cb2c5fba1aaca33aca51821b462f14 ---
def wintry():
 w=bpy.data.worlds.new('Ice Echo | late morning');w.use_nodes=True;s.world=w
 g=w.node_tree;g.nodes.clear()
 p=nd(g,'TexCoord','Celestial dome',-1862,451).outputs['Generated']
 n=nd(g,'SeparateXYZ','Altitude',-1666,549,{0:p}).outputs[2]
 t=nd(g,'MapRange','Horizon',-1431,584,{0:n,1:-.061,2:.287})
 c=nd(g,'ValToRGB','Sunrise',-1161,595,{0:t.outputs[0]},236)
 c.color_ramp.interpolation='EASE'
 c.color_ramp.elements[0].color=(*rgb('798da7'),1.)
 c.color_ramp.elements[1].color=(*rgb('235082'),1.)
 for a,v in [(.241,'ffd9b6'),(.413,'ffd5b9'),(.569,'d4e7f7'),(.745,'6697c4')]:
  c.color_ramp.elements.new(a).color=(*rgb(v),1.)
 streak=nd(g,'VectorMath','High cloud band',-1654,-48,{0:p,1:(1.,1.,7.811)});streak.operation='MULTIPLY'
 noise=nd(g,'TexNoise','Cirrus',-1396,-61,{0:streak.outputs[0],'Scale':7.341,'Detail':5.114,'Roughness':.548,'Distortion':.295})
 amount=nd(g,'MapRange','Thin cloud',-1132,98,{0:noise.outputs[0],1:.442,2:.822,3:0.,4:.514})
 blend=nd(g,'MixRGB','Ice cloud',-819,333,{0:amount.outputs[0],1:c.outputs[0],2:(.921,.973,1.,1.)})
 ray=nd(g,'LightPath','Lens only',-801,9)
 light=nd(g,'Background','Skylight',-552,321,{0:(.525,.688,.914,1.),1:.568})
 rim=nd(g,'Background','Polar sky',-537,543,{0:blend.outputs[0],1:1.364})
 mix=nd(g,'MixShader','Painterly horizon',-232,439,{0:ray.outputs['Is Camera Ray'],1:light.outputs[0],2:rim.outputs[0]})
 nd(g,'OutputWorld','To scene',65,417,{0:mix.outputs[0]})
 sun=bpy.data.lights.new('Sun | low crosslight','SUN');sun.energy=3.461;sun.angle=radians(5.311);sun.color=(1.,.823,.687)
 p=V((-301.,189.,133.))
 place(lighting,'Sun | low crosslight',sun,p,(-p).to_track_quat('-Z','Y').to_euler())
 for name,p,a1,col,wh,target in [('North bounce',(-73.,-133.,198.),248613,(1.,.847,.721),(81.,91.),(-3.,-27.,138.)),
   ('Ice shelf',(111.,-68.,161.),86913,(.537,.757,1.),(83.,89.),(0.,-6.,123.)),
   ('Blue rim',(62.,51.,184.),237417,(.637,.826,1.),(31.,97.),(0.,4.,142.))]:
  a2=bpy.data.lights.new(name,'AREA');a2.color=col;a2.shape='RECTANGLE';a2.energy=a1;a2.size,a2.size_y=wh
  place(lighting,name,a2,p,(V(target)-V(p)).to_track_quat('-Z','Y').to_euler())
wintry()
def shot(ID,label,aperture,keys):
 name=ID+' | '+label
 lens=bpy.data.cameras.new(name);lens.sensor_width=36.;lens.sensor_fit='HORIZONTAL';lens.clip_start=.462;lens.clip_end=7301.
 lens.dof.use_dof=True;lens.dof.aperture_fstop=aperture;lens.dof.aperture_blades=9
 c=place(cameras,name,lens)
 first=True
 for f,p,t,mm,offset in keys:
  c.location=p
  d=V(t)-V(p)
  r=d.to_track_quat('-Z','Y').to_euler()
  if not first:r.make_compatible(c.rotation_euler)
  first=False;c.rotation_euler=r
  lens.lens=mm;lens.dof.focus_distance=d.length+offset
  for prop in ['location','rotation_euler']:c.keyframe_insert(prop,frame=f,group='Travel')
  for prop in ['lens','dof.focus_distance']:lens.keyframe_insert(prop,frame=f,group='Focus')
 for ob,detail in [(c,'track'),(lens,'glass')]:
  ob.animation_data.action.name=ID+' | '+detail
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
 s.timeline_markers.new(name,frame=keys[0][0]).camera=c
 return c
S01=shot('S01','Traverse',.032,[
 (1,(-217.,-512.,113.),(31.,9.,92.),45.1,-11.),
 (27,(-188.,-471.,118.),(18.,-2.,91.1),44.6,-8.),
 (52,(-146.,-444.,121.),(1.5,-12.,87.5),40.91,-6.)])
S02=shot('S02','Sounding',.093,[
 (53,(41.,-173.,23.),(-20.,-40.,18.),51.1,-1.5),
 (63,(46.,-169.,28.),(-20.,-40.,18.7),51.8,-1.8),
 (68,(49.,-166.,32.1),(-20.,-40.,18.53),52.3,-2.),
 (74,(52.,-164.,43.16),(-18.,-39.,18.41),52.4,-3.),
 (80,(54.,-162.,88.),(-11.,-34.,60.6),50.6,-4.),
 (88,(53.,-161.,127.),(2.,-33.,102.),46.3,-6.),
 (96,(47.,-148.,158.),(14.,-36.,113.5),55.8,-10.),
 (104,(36.,-140.,166.),(16.,-42.,119.8),63.5,-5.)])
S03=shot('S03','Call',.055,[
 (105,(7.5,-124.,151.2),(-1.9,-31.,148.7),41.3,-.8),
 (112,(6.9,-123.,151.6),(-2.2,-30.7,150.3),42.,-.8),
 (123,(.4,-118.,156.1),(-6.5,-25.,156.4),43.1,-1.1),
 (134,(-7.2,-113.,158.7),(-8.2,-23.8,158.27),42.6,-1.3),
 (156,(-15.7,-107.,159.5),(-8.7,-23.6,158.15),42.7,-1.5)])
s.camera=S01;s.frame_set(1)
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.219


# --- 02_assets/source/production.py  /  SHA256 b3de4fe1a79210a672cfd4f8c6a530d9146f690e8a944fc1787da5f7169ea63f ---
from pathlib import Path
import bpy
from mathutils import Vector as V
here=Path(__file__).resolve().parent
s=bpy.context.scene;rig=s.objects['RIG | Traverse']
for action in bpy.data.actions:
 if action.name.startswith('Air | fade'):
  for fc in action.fcurves:
   for point in fc.keyframe_points:point.co.y*=1.753
   fc.update()
s.render.filepath='//../04_render/Review/IceEcho_'
s.render.image_settings.compression=55;s.render.use_persistent_data=False
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055;s.cycles.samples=32;s.cycles.adaptive_min_samples=8
s.cycles.use_animated_seed=False;s.cycles.seed=7187;s.cycles.device='CPU'
s.render.use_file_extension=True;s.render.use_overwrite=True
s.frame_set(1);s.camera=s.objects['S01 | Traverse']
s['Shot Notes']='S01 001-052 Traverse / S02 053-104 Sounding / S03 105-156 Call'
s['Coordinate System']='1 unit = 1 cm. +Z up, character faces -Y, anatomical left +X.'
s['Render Guide']='Use the three linked shot scenes or 05_edit/render.py. This master scene writes an optional continuous Review sequence.'
s['Rig Notes']='Pose the four controllers ending CTRL.L or CTRL.R. Facial properties are Blink, Focus and Call.'
rig['Performer']='Ice field geophysicist, adult, fictional. Armature and pose space are in centimetres.'
for idx in range(3):
 k=f'S0{idx+1}';a=1+idx*52;b=a+51
 scene=s.copy();scene.use_fake_user=True;scene.name=f'{k} | '+['Traverse','Sounding','Call'][idx]
 scene.frame_start=a;scene.frame_end=b;scene.frame_current=a
 scene.render.filepath=f'//../04_render/{k}/IceEcho_'
 cam=scene.objects[scene.name]
 scene.timeline_markers.clear();scene.timeline_markers.new(scene.name,frame=a).camera=cam
 scene.camera=cam
 scene['Render Guide']='Linked production shot. Change poses and optics from the master to affect all linked cameras and assets.'
bpy.context.window.scene=s;s.frame_set(1)
bpy.context.view_layer.update()
for i in bpy.context.selected_objects:i.select_set(False)
bpy.context.view_layer.objects.active=rig
for screen in bpy.data.screens:
 for area in screen.areas:
  for sp in area.spaces:
   if sp.type=='VIEW_3D':
    sp.region_3d.view_location=V((0.,-10.,89.))
    sp.region_3d.view_distance=245.
    sp.region_3d.view_camera_zoom=5.
    sp.region_3d.view_perspective='CAMERA'
    sp.overlay.show_overlays=False
    sp.clip_start=.087;sp.clip_end=10000.
    sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
    sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.curvature_ridge_factor=.47
   if sp.type=='FILE_BROWSER' and sp.params:
    sp.params.directory=b' '*1022;sp.params.directory=b'//'
for scene in bpy.data.scenes:
 if scene.sequence_editor:scene.sequence_editor_clear()
 print('SCENE',scene.name,len(scene.objects),scene.frame_start,scene.frame_end,scene.camera.name,scene.render.filepath)
for c in [x for x in s.objects if x.type=='CAMERA']:
 ac=c.animation_data.action
 print('CAM',c.name,c.data.dof.aperture_fstop,[str(i.name_display)for i in ac.slots])
 if len(ac.slots)>1:ac.name=c.name+' | camera and lens'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(rebuild_target),compress=True,relative_remap=False,check_existing=False)


print("REBUILT",rebuild_target.name)
