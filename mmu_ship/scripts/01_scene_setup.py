"""STEP 1 entry point. Run with Blender --background --python this_file.py."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
COL = {}
for n in ['REFERENCE','HULL','SUPERSTRUCTURE','ENGINE','LANDING_GEAR','DETAIL']:
    c = bpy.data.collections.new('MMU_'+n)
    bpy.context.scene.collection.children.link(c)
    COL[n] = c
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
scene['stage'] = 'STEP 2 / exterior form refinement'
scene['axes'] = 'X longitudinal: bow negative; Y lateral; Z up; meters'
root = bpy.data.objects.new('MMU_ShipRoot', None)
COL['HULL'].objects.link(root)
def material(name, color):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); return m
MAT = {'hull':material('Blockout / ivory',(.64,.69,.72)),
       'glass':material('Blockout / canopy mass',(.055,.18,.25)),
       'structure':material('Blockout / structural graphite',(.24,.30,.33)),
       'engine':material('Blockout / engineering',(.35,.40,.42))}
def mesh_obj(name, verts, faces, col, mat='hull', mirror=True, bevel=.35):
    me=bpy.data.meshes.new(name+'_Mesh'); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); COL[col].objects.link(ob); ob.parent=root
    ob.data.materials.append(MAT[mat]); ob.color=MAT[mat].diffuse_color
    if mirror:
        mod=ob.modifiers.new('Symmetry Y / editable half','MIRROR'); mod.use_axis=(False,True,False); mod.use_clip=True
    if bevel:
        mod=ob.modifiers.new('Blockout edge radius','BEVEL'); mod.width=bevel; mod.segments=2
    return ob
def loft(name, sections, col='HULL', mat='hull', bevel=.35):
    # Each station: longitudinal position, half width, bottom, top.
    verts=[]
    for x,w,lo,hi in sections:
        verts += [(x,0,lo),(x,w*.72,lo),(x,w,lo+(hi-lo)*.23),(x,w,hi-(hi-lo)*.22),(x,w*.78,hi),(x,0,hi)]
    faces=[tuple(reversed(range(6)))]
    for j in range(len(sections)-1):
        for k in range(5): faces.append((j*6+k,j*6+k+1,(j+1)*6+k+1,(j+1)*6+k))
    faces.append(tuple((len(sections)-1)*6+k for k in range(6)))
    return mesh_obj(name,verts,faces,col,mat,bevel=bevel)
def box(name, center, size, col, mat='hull', mirror=False, bevel=.3):
    x,y,z=center; a,b,c=[s/2 for s in size]
    v=[(x+i*a,y+j*b,z+k*c) for i,j,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    return mesh_obj(name,v,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],col,mat,mirror,bevel)
def beam(name,a,b,width,col,mat='structure',mirror=True):
    mid=(Vector(a)+Vector(b))/2; d=Vector(b)-Vector(a)
    ob=box(name,(0,0,0),(width,width,d.length),col,mat,False,.22)
    rotation=d.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in ob.data.vertices: v.co=rotation@v.co+mid
    if mirror:
        m=ob.modifiers.new('Symmetry Y','MIRROR');m.use_axis=(False,True,False)
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_move_up(modifier=m.name)
    return ob
def tube(name,x0,x1,y,z,r,col='ENGINE',mat='engine',mirror=True):
    verts=[]
    for x,rad in [(x0,r*.88),(x0+2,r),(x1-2,r),(x1,r*.88)]:
        for j in range(16):
            t=2*math.pi*j/16; verts.append((x,y+rad*math.cos(t),z+rad*math.sin(t)))
    faces=[tuple(reversed(range(16))),tuple(range(48,64))]
    for s in range(3):
        for j in range(16):faces.append((s*16+j,s*16+(j+1)%16,(s+1)*16+(j+1)%16,(s+1)*16+j))
    return mesh_obj(name,verts,faces,col,mat,mirror,.25)
for script in ['02_blockout.py','10_exterior_refinement.py','11_exterior_details.py','12_mechanical_systems.py','07_interiors.py','14_interior_facilities.py','15_vertical_circulation.py','16_enclosure.py','18_surface_cleanup.py','19_glazing_cleanup.py','20_trim_markings.py','08_materials.py','09_render_setup.py','13_interior_views.py','17_lookdev.py','21_surface_finish.py']:
    exec(compile((ROOT/'scripts'/script).read_text(encoding='utf-8'),str(ROOT/'scripts'/script),'exec'))



