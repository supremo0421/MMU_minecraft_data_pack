"""STEP 11: replace volumetric glazing with editable thin lateral skins."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
main=bpy.data.scenes.get('MMU_EXTERIOR',bpy.context.scene);bpy.context.window.scene=main
changed=[]
for name in ['MMU_Canopy','MMU_CommandBridge','MMU_PassengerRoof']:
    ob=bpy.data.objects[name]
    if ob.get('thin_glazing'):continue
    # Base geometry is an ordered half-section loft. Retain visible lateral skin,
    # omit center-plane crown/keel and end caps. Existing outer coordinates stay.
    me=ob.data;bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    remove=[f for f in bm.faces if len(f.verts)>4 or abs(f.normal.x)>.96 or f.normal.y<.12]
    bmesh.ops.delete(bm,geom=remove,context='FACES')
    loose=[v for v in bm.verts if not v.link_faces]
    if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.to_mesh(me);bm.free()
    # Room cutters were needed for the old solid mass. With a side skin they
    # would unnecessarily cut holes into the glazing itself.
    for mod in list(ob.modifiers):
        if mod.type in ['BOOLEAN','BEVEL','SOLIDIFY']:ob.modifiers.remove(mod)
    thick=ob.modifiers.new('Glazing thickness / inward 80mm','SOLIDIFY')
    thick.thickness=.08;thick.offset=-1;thick.use_even_offset=True
    bevel=ob.modifiers.new('Glass perimeter bevel','BEVEL');bevel.width=.012;bevel.segments=2
    for p in me.polygons:p.use_smooth=True
    ob['thin_glazing']=True;ob['glazing_thickness_m']=.08
    changed.append(name)

# Panels get a denser bilinear sampling on the final housing surface. This
# reduces facets crossing high-curvature areas; keep thickness and Mirror live.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
housing=bpy.data.objects['MMU_EngineHousing'].evaluated_get(dg)
for ob in list(main.objects):
    if not ob.name.startswith(('MMU_AftServicePanel_','MMU_AftServiceInset_')):continue
    xs=[v.co.x for v in ob.data.vertices];zs=[v.co.z for v in ob.data.vertices]
    xmin,xmax=min(xs),max(xs);zmin,zmax=min(zs),max(zs)
    offset=.12 if 'ServicePanel' in ob.name else .2
    n=12;v=[];f=[]
    for i in range(n+1):
        for j in range(n+1):
            x=xmin+(xmax-xmin)*i/n;z=zmin+(zmax-zmin)*j/n
            hit,loc,normal,index=housing.ray_cast(Vector((x,100,z)),Vector((0,-1,0)))
            if not hit:raise RuntimeError('Panel projection missed '+ob.name)
            v.append((x,loc.y+offset,z))
    for i in range(n):
        for j in range(n):
            a=i*(n+1)+j;f.append((a,a+1,a+n+2,a+n+1))
    mats=list(ob.data.materials);me=bpy.data.meshes.new(ob.name+'_SurfaceGrid');me.from_pydata(v,[],f);me.update();ob.data=me
    for mat in mats:me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    changed.append(ob.name)
main['glazing_cleanup']=11;main['stage']='STEP 11 / thin glazing and service panel surface fit'
# Keep cutaway source copies synchronized when running standalone.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for name in changed:
    dest=bpy.data.objects.get('CUT_'+name)
    if not dest:continue
    ev=bpy.data.objects[name].evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev);me.transform(ev.matrix_world)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True,clear_outer=False)
    bm.to_mesh(me);bm.free();dest.data=me
(ROOT/'output'/'glazing_cleanup.json').write_text(json.dumps({'stage':11,'changed':changed,'glass_thickness_local_m':.08,'limitations':['Lateral glazing skins; roof and sill seams need final trim','No claim of structural glass specification','No complete collision audit']},indent=2),encoding='utf-8')
print('MMU_GLAZING_CLEANUP_SUCCESS')
