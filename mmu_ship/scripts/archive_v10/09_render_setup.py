"""Validate evaluated geometry, save editable blend, export GLB, render 4 views."""
models=[o for o in root.children if o.type=='MESH' and not o.hide_render]
def bounds():
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); points=[]
    for ob in models:
        ev=ob.evaluated_get(dg)
        points.extend(ev.matrix_world@Vector(p) for p in ev.bound_box)
    return [min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]
mn,mx=bounds()
root.scale=tuple(t/(b-a) for t,a,b in zip((320,72,86),mn,mx))
mn,mx=bounds();root.location.z-=mn[2]
mn,mx=bounds()
report={'stage':8,'dimensions_m':[mx[i]-mn[i] for i in range(3)],'bounds':[mn,mx], 'mesh_objects':len(models),'mirror_objects':sum(any(m.type=='MIRROR' for m in o.modifiers) for o in models),'objects':[{'name':o.name,'collection':o.users_collection[0].name,'modifiers':[m.type for m in o.modifiers]} for o in models]}
report['revision']=9
report['width_interpretation']='72m hull beam; landing feet inside beam'
assert all(abs(v-t)<.01 for v,t in zip(report['dimensions_m'],(320,72,86))),report
(ROOT/'output'/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
im=bpy.data.images.load(str(ROOT/'reference'/'mmu_ship_reference.png')); im.pack()
ref=bpy.data.objects.new('MMU_Reference_Original',None);COL['REFERENCE'].objects.link(ref)
ref.empty_display_type='IMAGE';ref.data=im;ref.empty_display_size=320;ref.location=(0,50,43);ref.rotation_euler=(math.pi/2,0,0);ref.hide_render=True;ref.hide_set(True)
for path in sorted((ROOT/'reference').glob('supplement_*.png')):
    img=bpy.data.images.load(str(path));img.pack()
    ob=bpy.data.objects.new('MMU_Reference_'+path.stem,None);COL['REFERENCE'].objects.link(ob)
    ob.empty_display_type='IMAGE';ob.data=img;ob.empty_display_size=320;ob.hide_render=True;ob.hide_set(True)
def camera(name,pos,target,scale):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);COL['REFERENCE'].objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;d.clip_end=3000;return o
cams={'SIDE':camera('SIDE',(0,-500,43),(0,0,43),355),
      'FRONT':camera('FRONT',(-500,0,43),(0,0,43),112),
      'TOP':camera('TOP',(0,0,550),(0,0,0),355),
      'PERSPECTIVE':camera('PERSPECTIVE',(-350,-460,290),(0,0,40),365)}
cams['REAR']=camera('REAR',(500,0,43),(0,0,43),112)
cams['ENGINE_DETAIL']=camera('ENGINE_DETAIL',(235,-155,85),(119,0,31),135)
cams['LOWER_DETAIL']=camera('LOWER_DETAIL',(-25,-200,-65),(22,0,17),185)
cams['PERSPECTIVE'].data.type='PERSP';cams['PERSPECTIVE'].data.lens=48
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO';scene.display.shading.studiolight_rotate_z=.4
scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH'
scene.display.shading.background_type='WORLD';scene.world.color=(.075,.075,.075)
scene.render.image_settings.file_format='PNG';scene.render.resolution_percentage=100
scene.camera=cams['PERSPECTIVE']
bpy.ops.object.select_all(action='DESELECT')
for o in models:o.select_set(True)
bpy.context.view_layer.objects.active=models[0]
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.clip_end=3000
        area.spaces.active.region_3d.view_distance=380
        area.spaces.active.region_3d.view_location=(0,0,43)
        area.spaces.active.region_3d.view_rotation=cams['PERSPECTIVE'].rotation_euler.to_quaternion()
scene.render.resolution_x=1600;scene.render.resolution_y=900
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output'/'mmu_ship.blend'))
bpy.ops.export_scene.gltf(filepath=str(ROOT/'output'/'mmu_ship.glb'),export_format='GLB',use_selection=True,export_apply=True)
for name,cam in cams.items():
    scene.camera=cam
    scene.render.resolution_x=1000 if name in ['FRONT','REAR'] else 1600
    scene.render.resolution_y=1000 if name in ['FRONT','REAR'] else 700 if name in ['SIDE','TOP'] else 1000
    scene.render.filepath=str(ROOT/'output'/'renders'/(name.lower()+'.png'))
    bpy.ops.render.render(write_still=True)
print('MMU_BLOCKOUT_SUCCESS',json.dumps(report['dimensions_m']))








