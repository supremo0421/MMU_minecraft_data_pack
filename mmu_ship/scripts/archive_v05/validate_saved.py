"""Run against output/mmu_ship.blend to independently verify saved scene."""
import bpy, json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
assert s.unit_settings.system=='METRIC'
assert all(bpy.data.objects.get(n) and bpy.data.objects[n].type=='CAMERA' for n in ['SIDE','FRONT','TOP','PERSPECTIVE'])
assert all(bpy.data.collections.get('MMU_'+n) for n in ['REFERENCE','HULL','SUPERSTRUCTURE','ENGINE','LANDING_GEAR','DETAIL'])
dg=bpy.context.evaluated_depsgraph_get()
obs=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
points=[o.evaluated_get(dg).matrix_world@Vector(p) for o in obs for p in o.evaluated_get(dg).bound_box]
dim=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
assert all(abs(a-b)<.01 for a,b in zip(dim,[320,72,86]))
assert len(obs)>20
assert bpy.data.images.get('mmu_ship_reference.png').packed_file
result={'saved_blend_reopened':True,'dimensions_m':dim,'mesh_objects':len(obs),'cameras':sum(o.type=='CAMERA' for o in bpy.data.objects),'packed_reference':True}
result['stage']=s.get('stage')
result['window_count_both_sides']=s.get('paired_window_count',0)
result['packed_reference_count']=sum(bool(i.packed_file) for i in bpy.data.images)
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


