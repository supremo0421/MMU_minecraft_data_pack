"""Separate derived cutaway and linked plan scenes; exterior stays editable."""
import bmesh
main_scene=scene;main_scene.name='MMU_EXTERIOR'
def new_view_scene(name):
    sc=bpy.data.scenes.new(name);sc.world=main_scene.world
    sc.render.engine='BLENDER_WORKBENCH';sc.unit_settings.system='METRIC'
    sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL'
    sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH'
    sc.display.shading.background_type='WORLD'
    sc.render.resolution_x=1800;sc.render.resolution_y=800;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    return sc
def link_cutters(sc):
    for ob in COL['DETAIL'].objects:
        if ob.hide_render and ob.type=='MESH':sc.collection.objects.link(ob)
def view_cam(sc,name,pos,target,scale):
    data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data);sc.collection.objects.link(ob)
    ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    data.type='ORTHO';data.ortho_scale=scale;data.clip_end=3000;sc.camera=ob
    return ob
dg=bpy.context.evaluated_depsgraph_get()
cutscene=new_view_scene('MMU_CUTAWAY')
cutscene['note']='Derived evaluated positive-Y halves; regenerate after editing exterior.'
prefixes=('MMU_MainHull','MMU_ForwardUpperHull','MMU_Canopy','MMU_UpperPassenger','MMU_PassengerRoof','MMU_Command','MMU_Tower','MMU_Engine','MMU_LowerRib','MMU_Deck_','MMU_LowerKeel')
interior_obs=[o for key in ['INTERIOR_A','INTERIOR_B','INTERIOR_C','INTERIOR_CORE','INTERIOR_UPPER'] for o in COL[key].objects]
for source in models:
    if source not in interior_obs and not source.name.startswith(prefixes):continue
    ev=source.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev);me.transform(ev.matrix_world)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True,clear_outer=False)
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new('CUT_'+source.name,me);cutscene.collection.objects.link(ob)
view_cam(cutscene,'CUTAWAY_SIDE',(-10,-400,92),(-10,0,38),350)
cutscene.render.filepath=str(ROOT/'output'/'renders'/'cutaway.png')
bpy.ops.render.render(scene=cutscene.name,write_still=True)
for deck,z,labels,mats in deck_specs:
    sc=new_view_scene('MMU_PLAN_'+deck);sc.collection.objects.link(root)
    link_cutters(sc)
    sc.display.shading.show_shadows=False
    for ob in deck_objects[deck]:sc.collection.objects.link(ob)
    for ob in COL['INTERIOR_CORE'].objects:
        if '_'+deck+'_' in ob.name:sc.collection.objects.link(ob)
    for entry in [r for r in room_manifest if r['deck']==deck]:
        x=sum(entry['x_range'])/2;y=5.4
        for sign in [-1,1]:
            data=bpy.data.curves.new('PlanLabel','FONT');data.body=entry['use'];data.size=2;data.align_x='CENTER';data.align_y='CENTER';data.materials.append(MAT['cavity'])
            ob=bpy.data.objects.new('LABEL_'+deck+'_'+entry['use'],data);sc.collection.objects.link(ob)
            ob.location=(x*root.scale.x,y*sign*root.scale.y,z+3.6)
    view_cam(sc,'PLAN_'+deck,(-18,0,200),(-18,0,z),245)
    sc.render.resolution_y=600;sc.render.filepath=str(ROOT/'output'/'renders'/('plan_'+deck.lower()+'.png'))
    bpy.ops.render.render(scene=sc.name,write_still=True)
detail=new_view_scene('MMU_INTERIOR_DETAIL');detail.collection.objects.link(root)
link_cutters(detail)
for ob in deck_objects['A']:detail.collection.objects.link(ob)
view_cam(detail,'INTERIOR_MEDICAL_CREW',(-55,-65,135),(-20,0,37),80)
detail.render.resolution_y=1100;detail.render.filepath=str(ROOT/'output'/'renders'/'interior_detail.png')
bpy.ops.render.render(scene=detail.name,write_still=True)
circulation=new_view_scene('MMU_CIRCULATION_DETAIL');circulation.collection.objects.link(root)
link_cutters(circulation)
for ob in COL['INTERIOR_CORE'].objects:circulation.collection.objects.link(ob)
for deck in 'ABC':circulation.collection.objects.link(bpy.data.objects['MMU_Deck_'+deck+'_Floor'])
view_cam(circulation,'CIRCULATION_DETAIL',(36,-32,55),(4,12,32),40)
circulation.render.resolution_y=1400;circulation.render.filepath=str(ROOT/'output'/'renders'/'circulation_detail.png')
bpy.ops.render.render(scene=circulation.name,write_still=True)
aperture=new_view_scene('MMU_WINDOW_OPENINGS');aperture.collection.objects.link(root);link_cutters(aperture)
aperture.collection.objects.link(bpy.data.objects['MMU_MainHull'])
for ob in main_scene.objects:
    if ob.name.startswith('MMU_WindowFrame_'):aperture.collection.objects.link(ob)
for d in ['A','C']:
    for ob in deck_objects[d]:aperture.collection.objects.link(ob)
aperture['note']='Glazing intentionally omitted only in this inspection scene to show actual bores.'
view_cam(aperture,'WINDOW_OPENINGS',(-101,-80,40),(-98,-26,33),34)
aperture.render.resolution_y=1100;aperture.render.filepath=str(ROOT/'output'/'renders'/'window_openings.png')
bpy.ops.render.render(scene=aperture.name,write_still=True)
bpy.context.window.scene=main_scene;main_scene.camera=cams['PERSPECTIVE']
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'output'/'mmu_ship.blend'))
print('MMU_INTERIOR_VIEWS_SUCCESS')


