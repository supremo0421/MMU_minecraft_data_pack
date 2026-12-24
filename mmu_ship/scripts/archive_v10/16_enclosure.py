"""STEP 8: separable ceilings, open sliding door leaves, hollow hull and glazing."""
import bmesh
ceiling_col=bpy.data.collections.new('MMU_INTERIOR_CEILINGS');scene.collection.children.link(ceiling_col);COL['INTERIOR_CEILINGS']=ceiling_col
MAT['ceiling']=material('Interior / ceiling',(.78,.8,.78))
MAT['door']=material('Interior / door leaf',(.51,.59,.61))

for i,entry in enumerate(room_manifest):
    d=entry['deck'];z=entry['floor_z'];x0,x1=entry['x_range'];y0,y1=entry['y_range_positive'];mid=(x0+x1)/2
    ob=box('MMU_Ceiling_'+d+'_%02d'%i,(mid,(y0+y1)/2,z+3.45),(x1-x0,y1-y0,.18),'INTERIOR_CEILINGS','ceiling',True,.05)
    ob['deck']=d;ob['inspection']='Separate collection; omitted from cutaway and plan scenes'
    # Zone entrance is a 3m opening. Leaves are parked to either side.
    for side,dx in [('L',-2.25),('R',2.25)]:
        leaf=box('MMU_ZoneDoor_'+d+'_%02d_'%i+side,(mid+dx,3.78,z+1.35),(1.4,.12,2.7),'INTERIOR_'+d,'door',True,.05)
        leaf['state']='OPEN / static'
    box('MMU_ZoneDoor_'+d+'_%02d_Header'%i,(mid,3.76,z+2.9),(6.1,.3,.25),'INTERIOR_'+d,'structure',True,.04)
    # Cabin subroom doors match STEP 6 opening centers, also parked open.
    use=entry['use']
    if use in ['Crew','Habitat','Medical','Research']:
        cells=4 if use in ['Crew','Habitat'] else 2;cw=(x1-x0)/cells
        for k in range(cells):
            cx=x0+(k+.5)*cw
            box('MMU_RoomDoor_'+d+'_%02d_%02d'%(i,k),(cx+1.75,6.79,z+1.35),(1.6,.12,2.7),'INTERIOR_'+d,'door',True,.04)
            box('MMU_RoomDoorTrack_'+d+'_%02d_%02d'%(i,k),(cx+.85,6.78,z+2.9),(3.6,.25,.18),'INTERIOR_'+d,'structure',True,.035)

# Hollowing makes window bores penetrate the exterior wall rather than a solid hull.
inner=rounded('MMU_Cutter_HullInterior',[(-145,18,23,39),(-132,27,21,41),(-108,30,21,41),(-68,32,21,42),(-25,33,22,43),(25,33,23,44),(66,32,24,44),(99,29,27,45),(130,23,33,46),(151,13,37,46)],'DETAIL','structure',0)
inner.hide_render=True;inner.hide_set(True);inner.display_type='WIRE'
bm=bmesh.new();bm.from_mesh(inner.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(inner.data);bm.free()
difference(bpy.data.objects['MMU_MainHull'],inner)

# One combined manifold cutter with disconnected prisms, all windows mirrored by
# spanning Y. A single Boolean on the hull avoids a long 44-modifier chain.
verts=[];faces=[];window_centers=[]
for row,z in [('Lower',27),('Upper',37)]:
    for i,x in enumerate(range(-124,80,9)):
        if row=='Lower' and x>62:continue
        base=len(verts)
        verts.extend((xx,yy,zz) for xx,yy,zz in [(x+.5,-45,z-1.2),(x+5.3,-45,z-1.2),(x+5.3,45,z-1.2),(x+.5,45,z-1.2),(x+.5,-45,z+1.2),(x+5.3,-45,z+1.2),(x+5.3,45,z+1.2),(x+.5,45,z+1.2)])
        faces.extend(tuple(base+k for k in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        window_centers.append((x+2.9,z))
bores=mesh_obj('MMU_Cutter_WindowBores',verts,faces,'DETAIL','structure',False,0)
bores.hide_render=True;bores.hide_set(True);bores.display_type='WIRE'
difference(bpy.data.objects['MMU_MainHull'],bores)
for ob in list(root.children):
    if ob.name.startswith('MMU_WindowFrame_'):difference(ob,bores)

# True transmissive material. Workbench keeps its blue identification color;
# Material Preview / rendered engines evaluate the transmission shader.
glass=bpy.data.materials.new('MMU_Glass_Transmission');glass.use_nodes=True;glass.diffuse_color=(.22,.48,.59,1)
bsdf=glass.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value=(.72,.88,.94,1)
bsdf.inputs['Roughness'].default_value=.12
bsdf.inputs['IOR'].default_value=1.45
bsdf.inputs['Transmission Weight'].default_value=1
for ob in list(root.children):
    if ob.name.startswith('MMU_Window_') or ob.name in ['MMU_Canopy','MMU_CommandBridge','MMU_PassengerRoof']:
        ob.data.materials.clear();ob.data.materials.append(glass)
        ob['glazing']='Transmission material; Workbench preview stays opaque'
for d,_,_,_ in deck_specs:deck_objects[d]=list(COL['INTERIOR_'+d].objects)
scene['stage']='STEP 8 / interior enclosure and exterior fenestration'
scene['fenestration']='88 bores through hollow main hull and frames; transmissive separate panes'
scene['ceiling_visibility']='MMU_INTERIOR_CEILINGS only in exterior scene; absent from inspection scenes'
(ROOT/'output'/'enclosure.json').write_text(json.dumps({'window_centers_positive_side':window_centers,'opening_count_both_sides':88,'glazing_ior':1.45,'door_state':'open, static','ceilings':'separate collection','limitations':['Workbench does not show glass transmission','No door animation','Exterior window rows retain earlier draft heights','Ceiling and shell junctions require final detailing']},indent=2),encoding='utf-8')
