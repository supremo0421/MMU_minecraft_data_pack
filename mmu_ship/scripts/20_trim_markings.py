"""STEP 12: boundary-derived glazing seals and readable ship identification."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
main=bpy.data.scenes.get('MMU_EXTERIOR',bpy.context.scene);bpy.context.window.scene=main
root=bpy.data.objects['MMU_ShipRoot'];col=bpy.data.collections['MMU_DETAIL']
for ob in list(main.objects):
    if ob.name.startswith(('MMU_GlassSeal_','MMU_Marking_')):bpy.data.objects.remove(ob,do_unlink=True)
seal=bpy.data.materials.get('MMU_SealGraphite') or bpy.data.materials.new('MMU_SealGraphite')
seal.diffuse_color=(.055,.075,.085,1);seal.use_nodes=True
bs=seal.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=seal.diffuse_color;bs.inputs['Roughness'].default_value=.48
ink=bpy.data.materials.get('MMU_MarkingInk') or bpy.data.materials.new('MMU_MarkingInk')
ink.diffuse_color=(.055,.095,.12,1);ink.use_nodes=True
bs=ink.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=ink.diffuse_color;bs.inputs['Roughness'].default_value=.4
created=[]
for name in ['MMU_Canopy','MMU_CommandBridge','MMU_PassengerRoof']:
    source=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(source.data)
    verts=[];faces=[];segments=0
    for edge in bm.edges:
        if not edge.is_boundary:continue
        a,b=[v.co.copy() for v in edge.verts]
        if abs(a.y)<.001 and abs(b.y)<.001:continue
        direction=b-a
        if direction.length<.001:continue
        tangent=direction.normalized();axis=Vector((0,0,1))
        if abs(tangent.dot(axis))>.9:axis=Vector((0,1,0))
        u=tangent.cross(axis).normalized();v=tangent.cross(u).normalized()
        start=len(verts);r=.13 if name=='MMU_Canopy' else .09
        for p in [a,b]:
            for j in range(8):
                t=2*math.pi*j/8;verts.append(tuple(p+r*(u*math.cos(t)+v*math.sin(t))))
        for j in range(8):faces.append((start+j,start+(j+1)%8,start+8+(j+1)%8,start+8+j))
        segments+=1
    bm.free()
    me=bpy.data.meshes.new(name+'_BoundarySeal');me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new('MMU_GlassSeal_'+name,me);col.objects.link(ob);ob.parent=root;me.materials.append(seal)
    for p in me.polygons:p.use_smooth=True
    m=ob.modifiers.new('Seal symmetry Y','MIRROR');m.use_axis=(False,True,False);m.use_clip=True
    ob['boundary_segments']=segments;created.append(ob.name)

# Legible text on the broad swept aft buttress. Local surface interpolated from
# the observed source slab at y=29; right side is rotated to read correctly.
def marking(name,text,x,y,z,size,side):
    data=bpy.data.curves.new(name,'FONT');data.body=text;data.align_x='CENTER';data.size=size;data.extrude=.008;data.bevel_depth=.004
    ob=bpy.data.objects.new(name,data);col.objects.link(ob);ob.parent=root
    ob.location=(x,y,z)
    ob.rotation_euler=(math.pi/2,0,0) if side<0 else (math.pi/2,0,math.pi)
    data.materials.append(ink)
    # Exportable mesh, leaving the label string as an object property.
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target='MESH');ob['label']=text;created.append(ob.name)
for side in [-1,1]:
    marking('MMU_Marking_Identity_'+str(side),'MMU',88,side*29.035,48,2.4,side)
    marking('MMU_Marking_Registry_'+str(side),'NMIXX / 01',89,side*29.04,46.3,.65,side)
main['trim_markings']=12;main['stage']='STEP 12 / glazing perimeter seals and ship markings'
(ROOT/'output'/'trim_markings.json').write_text(json.dumps({'stage':12,'objects':created,'notes':['Markings are modeled text, not a traced logo','Seals follow base glass boundary edges','No final texture or weathering pass']},indent=2),encoding='utf-8')
print('MMU_TRIM_MARKINGS_SUCCESS')
