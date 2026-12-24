"""STEP 9. Can run against an existing mmu_ship.blend, or after scene generation."""
import bpy, json, bmesh
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
if ROOT.name=='scripts':ROOT=ROOT.parent
# __file__ is the entry script during composed execution and this script standalone.
exec(compile((ROOT/'scripts'/'08_materials.py').read_text(encoding='utf-8'),'08_materials.py','exec'))
main=bpy.data.scenes['MMU_EXTERIOR'];bpy.context.window.scene=main
root=bpy.data.objects['MMU_ShipRoot']
for old in list(bpy.data.collections):
    if old.name.startswith(('MMU_EXTERIOR_LIGHTING','MMU_INTERIOR_DETAIL_LIGHTING')):
        for ob in list(old.objects):bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.collections.remove(old)
glass=bpy.data.materials.get('MMU_Glass_Transmission')
if glass:
    bs=glass.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.36,.65,.78,1)
    bs.inputs['Roughness'].default_value=.16
# Fix consistently inward primitive box normals on source objects, without applying modifiers.
for ob in list(main.objects):
    if ob.type=='MESH' and len(ob.data.vertices)==8 and not ob.hide_render:
        bm=bmesh.new();bm.from_mesh(ob.data)
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data);bm.free()
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for dev in prefs.devices:dev.use=dev.type=='OPTIX'
    gpu=any(d.use for d in prefs.devices)
except Exception:gpu=False
def setup(sc):
    sc.render.engine='CYCLES';sc.cycles.device='GPU' if gpu else 'CPU'
    sc.cycles.samples=48;sc.cycles.use_denoising=True
    sc.cycles.max_bounces=10;sc.cycles.transmission_bounces=8
    sc.render.resolution_x=1440;sc.render.resolution_y=1000;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.exposure=-.8 if sc==main else -.45
    world=bpy.data.worlds.new(sc.name+'_StudioWorld');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.19,.23,.29,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.3;sc.world=world
    col=bpy.data.collections.new(sc.name+'_LIGHTING');sc.collection.children.link(col)
    return col
def area(col,name,pos,target,power,size,color):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
    ob=bpy.data.objects.new(name,data);col.objects.link(ob);ob.location=pos
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
col=setup(main)
area(col,'MMU_Key',(-110,-140,210),(0,0,35),2800000,160,(1,.91,.8))
area(col,'MMU_Fill',(-150,110,100),(-60,0,35),1800000,130,(.65,.8,1))
area(col,'MMU_Rim',(110,90,190),(65,0,35),3500000,110,(.78,.88,1))
area(col,'MMU_FrontSoftbox',(-230,-20,70),(-100,0,35),650000,85,(1,1,1))
main.camera=bpy.data.objects['PERSPECTIVE']
main.render.filepath=str(ROOT/'output'/'renders'/'beauty_exterior.png')
main['stage']='STEP 10 / engine roundness and exterior panel fit' if main.get('surface_cleanup') else 'STEP 9 / PBR material and studio lighting first pass'
if main.get('glazing_cleanup'):main['stage']='STEP 11 / thin glazing and service panel surface fit'
if main.get('trim_markings'):main['stage']='STEP 12 / glazing perimeter seals and ship markings'
bpy.ops.render.render(scene=main.name,write_still=True)
main.camera=bpy.data.objects['ENGINE_DETAIL'];main.render.filepath=str(ROOT/'output'/'renders'/'beauty_engines.png')
if main.get('glazing_cleanup'):main['stage']='STEP 11 / thin glazing and service panel surface fit'
if main.get('trim_markings'):main['stage']='STEP 12 / glazing perimeter seals and ship markings'
bpy.ops.render.render(scene=main.name,write_still=True)
interior=bpy.data.scenes['MMU_INTERIOR_DETAIL'];col=setup(interior)
area(col,'MMU_InteriorKey',(-25,-12,68),(-20,0,37),42000,35,(1,.9,.77))
area(col,'MMU_InteriorFill',(-5,30,65),(-20,0,37),35000,30,(.72,.85,1))
interior.render.filepath=str(ROOT/'output'/'renders'/'beauty_interior.png')
bpy.ops.render.render(scene=interior.name,write_still=True)
bpy.context.window.scene=main;main.camera=bpy.data.objects['PERSPECTIVE']
main.render.filepath=str(ROOT/'output'/'renders'/'beauty_exterior.png')
bpy.ops.object.select_all(action='DESELECT')
for ob in root.children:
    if ob.type=='MESH' and not ob.hide_render:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'output'/'mmu_ship.glb'),export_format='GLB',use_selection=True,export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output'/'mmu_ship.blend'))
report_path=ROOT/'output'/'validation.json'
report=json.loads(report_path.read_text(encoding='utf-8'));report['stage']=12 if main.get('trim_markings') else 11 if main.get('glazing_cleanup') else 10 if main.get('surface_cleanup') else 9;report['revision']=report['stage']+1;report['renderer']='Cycles';report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
(ROOT/'output'/'lookdev.json').write_text(json.dumps({'stage':9,'renderer':'Cycles','device':'OPTIX' if gpu else 'CPU','samples':48,'view_transform':'AgX','renders':['beauty_exterior.png','beauty_engines.png','beauty_interior.png'],'limits':['First material and lighting pass','No final texture painting','Inspection scenes retain Workbench except interior detail']},indent=2),encoding='utf-8')
print('MMU_LOOKDEV_SUCCESS')



