"""STEP 10: source geometry repair; standalone on current blend or in full build."""
import bpy, math, bmesh, json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
main=bpy.data.scenes.get('MMU_EXTERIOR',bpy.context.scene)
bpy.context.window.scene=main
repairs=[]
# Rebuild circular engine housing bases with the same stations and bounds.
# Preserve every object's modifiers, material assignments, parent and transform.
for name,y,z in [('MMU_Engine_L_Mirrored_R',14,24),('MMU_Engine_Center',0,45)]:
    ob=bpy.data.objects[name];v=[];f=[];n=64
    for x,r in [(117,9.68),(119,11),(160,11),(162,9.68)]:
        for j in range(n):
            a=2*math.pi*j/n;v.append((x,y+r*math.cos(a),z+r*math.sin(a)))
    f=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
    for k in range(3):
        for j in range(n):f.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
    materials=list(ob.data.materials)
    me=bpy.data.meshes.new(name+'_64_Segment');me.from_pydata(v,[],f);me.update()
    ob.data=me
    for mat in materials:me.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    ob['surface_revision']='64-segment cylindrical housing, preserved Boolean stack'
    repairs.append(name)
# Project existing service panel samples to the final evaluated housing instead
# of retaining ray-cast kinks from an earlier revision. Retain panel topology.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
housing=bpy.data.objects['MMU_EngineHousing'].evaluated_get(dg)
for ob in list(main.objects):
    if not ob.name.startswith(('MMU_AftServicePanel_','MMU_AftServiceInset_')):continue
    offset=.08 if ob.name.startswith('MMU_AftServicePanel_') else .2
    for vert in ob.data.vertices:
        p=vert.co
        hit,loc,normal,index=housing.ray_cast(Vector((p.x,100,p.z)),Vector((0,-1,0)))
        if hit:vert.co.y=loc.y+offset
    for mod in ob.modifiers:
        if mod.type=='SOLIDIFY':mod.thickness=.035;mod.offset=0
        if mod.type=='BEVEL':mod.width=.02
    repairs.append(ob.name)
# Broad tower faces stay planar; weighted corner shading reduces false bulges.
for name in ['MMU_AftShoulder','MMU_CommandTower','MMU_PassengerRoofEave','MMU_CommandRoofLip']:
    ob=bpy.data.objects.get(name)
    if not ob:continue
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    if not ob.modifiers.get('Surface weighted normals'):
        mod=ob.modifiers.new('Surface weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=50
    repairs.append(name)
main['surface_cleanup']=10
main['stage']='STEP 10 / engine roundness and exterior panel fit'
(ROOT/'output'/'surface_cleanup.json').write_text(json.dumps({'stage':10,'objects':repairs,'engine_radial_segments':64,'preserved':['object transforms','Boolean stacks','dimensions','interiors'],'remaining':['Reference silhouette is still approximate','Canopy optical thickness','Panel topology and design detailing']},indent=2),encoding='utf-8')
# Refresh derived cutaway snapshots for repaired source objects in standalone mode.
if bpy.data.scenes.get('MMU_CUTAWAY'):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for name in repairs:
        dest=bpy.data.objects.get('CUT_'+name)
        if not dest:continue
        ev=bpy.data.objects[name].evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev);me.transform(ev.matrix_world)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True,clear_outer=False)
        bm.to_mesh(me);bm.free();dest.data=me
print('MMU_SURFACE_CLEANUP_SUCCESS',len(repairs))
