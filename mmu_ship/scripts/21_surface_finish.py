"""STEP 13: procedural finish and orthographic Cycles review images.
No geometry displacement. GLB uses explicit constant PBR fallback values.
"""
import bpy,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
main=bpy.data.scenes['MMU_EXTERIOR'];bpy.context.window.scene=main
records=[]
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if not bs or 'Glass' in mat.name:continue
    name=mat.name.lower()
    if any(x in name for x in ['screen','display','core blue','marking','seal']):continue
    metal=bs.inputs['Metallic'].default_value
    kind='fabric' if 'cushion' in name else 'metal' if metal>.5 else 'paint'
    # Scale is local meters, avoiding a different grain size for each object.
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    for node in list(nodes):
        if node.name.startswith('MMU_Finish_'):nodes.remove(node)
    coord=nodes.new('ShaderNodeTexCoord');coord.name='MMU_Finish_Coordinates';coord.location=(-700,-200)
    noise=nodes.new('ShaderNodeTexNoise');noise.name='MMU_Finish_Grain';noise.location=(-500,-200)
    noise.inputs['Scale'].default_value=160 if kind=='fabric' else 75 if kind=='metal' else 110
    noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.6
    links.new(coord.outputs['Object'],noise.inputs['Vector'])
    ramp=nodes.new('ShaderNodeMapRange');ramp.name='MMU_Finish_Roughness';ramp.location=(-240,-100)
    low,high=(.7,.86) if kind=='fabric' else (.27,.38) if kind=='metal' else (.3,.4)
    ramp.inputs['To Min'].default_value=low;ramp.inputs['To Max'].default_value=high
    links.new(noise.outputs['Fac'],ramp.inputs['Value']);links.new(ramp.outputs['Result'],bs.inputs['Roughness'])
    bump=nodes.new('ShaderNodeBump');bump.name='MMU_Finish_MicroNormal';bump.location=(-180,-300)
    bump.inputs['Strength'].default_value=.16 if kind=='fabric' else .09
    bump.inputs['Distance'].default_value=.001 if kind=='fabric' else .0002
    links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mat['finish_type']=kind;mat['finish_roughness_fallback']=(low+high)/2
    records.append({'material':mat.name,'type':kind,'roughness_range':[low,high]})

prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    main.cycles.device='GPU'
except Exception:main.cycles.device='CPU'
main.render.engine='CYCLES';main.cycles.samples=96;main.cycles.use_denoising=True
main['stage']='STEP 13 / procedural surface finish and orthographic review'
main['surface_finish']=13
for camera,file,width,height in [('PERSPECTIVE','beauty_exterior',1600,1100),('ENGINE_DETAIL','beauty_engines',1600,1100),('SIDE','beauty_side',1800,750),('REAR','beauty_rear',1100,1100)]:
    main.camera=bpy.data.objects[camera];main.render.resolution_x=width;main.render.resolution_y=height
    main.render.filepath=str(ROOT/'output'/'renders'/(file+'.png'))
    bpy.ops.render.render(scene=main.name,write_still=True)
interior=bpy.data.scenes['MMU_INTERIOR_DETAIL'];interior.cycles.samples=96
interior.render.filepath=str(ROOT/'output'/'renders'/'beauty_interior.png')
bpy.ops.render.render(scene=interior.name,write_still=True)

# glTF cannot carry arbitrary procedural Blender graphs. Export documented
# average roughness without pretending procedural grain was baked into textures.
saved=[]
for mat in bpy.data.materials:
    if 'finish_roughness_fallback' not in mat:continue
    bs=mat.node_tree.nodes.get('Principled BSDF')
    for socket in [bs.inputs['Roughness'],bs.inputs['Normal']]:
        for link in list(socket.links):
            saved.append((mat,link.from_socket,link.to_socket));mat.node_tree.links.remove(link)
    bs.inputs['Roughness'].default_value=mat['finish_roughness_fallback']
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.data.objects['MMU_ShipRoot'].children:
    if ob.type=='MESH' and not ob.hide_render:ob.select_set(True)
try:bpy.ops.export_scene.gltf(filepath=str(ROOT/'output'/'mmu_ship.glb'),export_format='GLB',use_selection=True,export_apply=True)
finally:
    for mat,source,target in saved:mat.node_tree.links.new(source,target)
main.camera=bpy.data.objects['PERSPECTIVE'];main.render.resolution_x=1600;main.render.resolution_y=1100
main.render.filepath=str(ROOT/'output'/'renders'/'beauty_exterior.png')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output'/'mmu_ship.blend'))
report=json.loads((ROOT/'output'/'validation.json').read_text(encoding='utf-8'));report['stage']=13;report['revision']=14
(ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
(ROOT/'output'/'surface_finish.json').write_text(json.dumps({'stage':13,'materials':records,'samples':96,'geometry_displacement':False,'glb':'Constant average roughness fallback; procedural grain is Blender-only','renders':['beauty_exterior','beauty_engines','beauty_side','beauty_rear','beauty_interior']},indent=2),encoding='utf-8')
print('MMU_SURFACE_FINISH_SUCCESS',len(records))
