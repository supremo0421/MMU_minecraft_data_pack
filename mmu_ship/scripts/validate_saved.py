"""Run against output/mmu_ship.blend to independently verify saved scene."""
import bpy, json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
assert s.unit_settings.system=='METRIC'
assert all(bpy.data.objects.get(n) and bpy.data.objects[n].type=='CAMERA' for n in ['SIDE','FRONT','TOP','PERSPECTIVE'])
assert all(bpy.data.collections.get('MMU_'+n) for n in ['REFERENCE','HULL','SUPERSTRUCTURE','ENGINE','LANDING_GEAR','DETAIL'])
dg=bpy.context.evaluated_depsgraph_get()
def envelope_hull():
    if not s.get('fenestration'):return bpy.data.objects['MMU_MainHull'].evaluated_get(dg)
    from mathutils.bvhtree import BVHTree
    me=bpy.data.objects['MMU_MainHull'].data
    tree=BVHTree.FromPolygons([v.co for v in me.vertices],[list(p.vertices) for p in me.polygons])
    class Envelope:
        def ray_cast(self,origin,direction):
            loc,normal,index,dist=tree.ray_cast(origin,direction)
            return loc is not None,loc,normal,index
    return Envelope()
obs=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
points=[o.evaluated_get(dg).matrix_world@Vector(p) for o in obs for p in o.evaluated_get(dg).bound_box]
dim=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
assert all(abs(a-b)<.01 for a,b in zip(dim,[320,72,86]))
assert len(obs)>20
assert bpy.data.images.get('mmu_ship_reference.png').packed_file
result={'saved_blend_reopened':True,'dimensions_m':dim,'mesh_objects':len(obs),'cameras':sum(o.type=='CAMERA' for o in bpy.data.objects),'packed_reference':True}
result['stage']=s.get('stage')
result['window_count_both_sides']=s.get('paired_window_count',0)
result['packed_reference_count']=sum(bool(i.packed_file) for i in bpy.data.images)
if s.get('fenestration'):
    hull=bpy.data.objects['MMU_MainHull'].evaluated_get(dg)
    count=0
    for row,z in [('Lower',27),('Upper',37)]:
        for i,x in enumerate(range(-124,80,9)):
            if row=='Lower' and x>62:continue
            assert not hull.ray_cast(Vector((x+2.9,100,z)),Vector((0,-1,0)))[0],(row,i)
            frame=bpy.data.objects['MMU_WindowFrame_'+row+'_%02d'%i].evaluated_get(dg)
            assert not frame.ray_cast(Vector((x+2.9,100,z)),Vector((0,-1,0)))[0]
            count+=2
    mat=bpy.data.materials['MMU_Glass_Transmission']
    assert mat.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value==1
    ceilings=bpy.data.collections['MMU_INTERIOR_CEILINGS']
    assert len(ceilings.objects)==15
    assert not any(o.name.startswith('MMU_Ceiling_') for o in bpy.data.scenes['MMU_PLAN_A'].objects)
    result['verified_window_bores_both_sides']=count
    result['transmission_shader_verified']=True
    result['separate_ceiling_panels_both_sides']=30
if s.get('circulation'):
    for deck in ['A','B']:
        floor=bpy.data.objects['MMU_Deck_'+deck+'_Floor'].evaluated_get(dg)
        for x,y in [(5,10),(4,16.8)]:
            assert not floor.ray_cast(Vector((x,y,100)),Vector((0,0,-1)))[0],(deck,x,y)
        assert floor.ray_cast(Vector((-20,0,100)),Vector((0,0,-1)))[0]
    assert bpy.data.objects.get('MMU_ObservationFloor') and bpy.data.objects.get('MMU_CommandInteriorFloor')
    result['lift_and_stair_floor_openings_verified']=True
    result['upper_destinations_present']=True
if s.get('facility_units_both_sides'):
    facilities=[o for o in s.objects if o.get('facility')]
    assert len(facilities)>100
    assert bpy.data.scenes.get('MMU_INTERIOR_DETAIL')
    blocked=[o.name for o in facilities if min(v.co.y for v in o.data.vertices)<3]
    assert not blocked,blocked
    hull=envelope_hull()
    outside=[]
    for ob in facilities:
        for v in ob.data.vertices:
            p=v.co
            hit,loc,normal,index=hull.ray_cast(Vector((p.x,100,p.z)),Vector((0,-1,0)))
            if not hit or loc.y+.15<abs(p.y):outside.append(ob.name);break
    assert not outside,outside
    result['facility_components']=len(facilities)
    result['facility_units_both_sides']=s['facility_units_both_sides']
    result['main_corridor_clear_of_facilities']=True
    result['facility_vertices_inside_hull']=True
if s.get('deck_floor_levels_m'):
    assert all(bpy.data.scenes.get(n) for n in ['MMU_EXTERIOR','MMU_CUTAWAY','MMU_PLAN_A','MMU_PLAN_B','MMU_PLAN_C'])
    assert all(bpy.data.objects.get('MMU_Deck_'+d+'_Floor') for d in 'ABC')
    zones=[o for o in s.objects if o.get('blockout_only')]
    assert len(zones)==15
    hull=envelope_hull()
    outside=[]
    for ob in zones:
        for v in ob.data.vertices:
            p=v.co
            hit,loc,normal,index=hull.ray_cast(Vector((p.x,100,p.z)),Vector((0,-1,0)))
            if not hit or loc.y+0.1<abs(p.y):outside.append(ob.name);break
    assert not outside,outside
    result['interior_decks']=3
    result['room_zones_both_sides']=len(zones)*2
    result['room_zone_vertices_inside_hull']=True
    result['interior_view_scenes_verified']=True
if s.get('mechanical_scope'):
    for name in ['MMU_Drive_Pair_NozzleLiner','MMU_Drive_Center_GuideVanes','MMU_Intake_CompressorVanes','MMU_UtilityTrunk_00','MMU_EngineFeed_00']:
        assert bpy.data.objects.get(name),name
    result['mechanical_objects_verified']=True
if s.get('paired_window_count'):
    assert s['paired_window_count']>=80
    assert any(o.name.startswith('MMU_ForwardRoofPanel') for o in obs)
    assert any(o.name.startswith('MMU_RibLongitudinalTie') for o in obs)
Path(bpy.data.filepath).with_name('reopen_validation.json').write_text(json.dumps(result,indent=2))
print('REOPEN_VALIDATION_SUCCESS',result)



