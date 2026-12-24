"""STEP 7: stair flights, lift openings and upper destination spaces."""
for n in ['INTERIOR_UPPER']:
    c=bpy.data.collections.new('MMU_'+n);scene.collection.children.link(c);COL[n]=c
for ob in list(COL['INTERIOR_CORE'].objects):
    if ob.name.startswith('MMU_Lift_'):bpy.data.objects.remove(ob,do_unlink=True)
def cutter(name,center,size,mir=True):
    ob=box(name,center,size,'DETAIL','structure',mir,0)
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    ob.hide_render=True;ob.hide_set(True);ob.display_type='WIRE';return ob
def difference(ob,cut):
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    m=ob.modifiers.new('Circulation opening / live Boolean','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cut
shaft=cutter('MMU_Cutter_MainLift',(5,10,43),(4.2,4.2,40))
stairs=cutter('MMU_Cutter_Stairwell',(4.6,16.8,33),(9.8,5.2,9))
for d in ['B','A']:
    difference(bpy.data.objects['MMU_Deck_'+d+'_Floor'],shaft)
    difference(bpy.data.objects['MMU_Deck_'+d+'_Floor'],stairs)
for name in ['MMU_MainHull','MMU_UpperPassenger','MMU_PassengerRoof']:
    difference(bpy.data.objects[name],shaft)
for x in [2.7,7.3]:
    for y in [7.7,12.3]:
        beam('MMU_MainLift_Guide_%s_%s'%(x,y),(x,y,24),(x,y,58),.22,'INTERIOR_CORE','structure')
for label,z in [('C',24),('B',29.5),('A',36.5),('OBS',44),('UPPER',58)]:
    box('MMU_Lift_'+label+'_Threshold',(5,6.4,z+.1),(5.8,2.6,.2),'INTERIOR_CORE','passage',True,.04)
    for x in [2.7,7.3]:
        beam('MMU_Lift_'+label+'_DoorPost_'+str(x),(x,7.6,z),(x,7.6,z+2.8),.16,'INTERIOR_CORE','panel')
    beam('MMU_Lift_'+label+'_DoorHeader',(2.7,7.6,z+2.8),(7.3,7.6,z+2.8),.16,'INTERIOR_CORE','panel')
box('MMU_MainLift_CarFloor',(5,10,36.6),(3.7,3.7,.2),'INTERIOR_CORE','passage',True,.08)
for x in [3.2,6.8]:
    box('MMU_MainLift_CarSide_'+str(x),(x,10,37.8),(.12,3.7,2.5),'INTERIOR_CORE','wall',True,.05)
box('MMU_MainLift_CarBack',(5,11.8,37.8),(3.6,.12,2.5),'INTERIOR_CORE','wall',True,.05)

# Paired switchback stairs in the reserved gap x=-2..10, outside the central aisle.
stair_manifest=[]
for label,low,high in [('CB',24,29.5),('BA',29.5,36.5)]:
    rise=(high-low)/2;count=math.ceil(rise/.22);run=7.5;dx=run/count
    for flight in [0,1]:
        y=15.3 if flight==0 else 18.1
        base=low+flight*rise
        for i in range(count):
            x=.3+(i+.5)*dx if flight==0 else 7.8-(i+.5)*dx
            z=base+(i+1)*rise/count
            box('MMU_Stair_'+label+'_%d_Tread_%02d'%(flight,i),(x,y,z-.1),(dx+.03,1.65,.2),'INTERIOR_CORE','passage',True,.025)
        start=(.3,y,low) if flight==0 else (7.8,y,low+rise)
        end=(7.8,y,low+rise) if flight==0 else (.3,y,high)
        beam('MMU_Stair_'+label+'_%d_Stringer'%flight,start,end,.28,'INTERIOR_CORE','structure')
        for offset in [-.85,.85]:
            a=(start[0],y+offset,start[2]+1.05);b=(end[0],y+offset,end[2]+1.05)
            beam('MMU_Stair_'+label+'_%d_Handrail_%s'%(flight,offset),a,b,.085,'INTERIOR_CORE','panel')
            for t in [0,.5,1]:
                x=start[0]+(end[0]-start[0])*t;z=start[2]+(end[2]-start[2])*t
                beam('MMU_Stair_'+label+'_%d_Post_%s_%s'%(flight,offset,t),(x,y+offset,z),(x,y+offset,z+1.05),.07,'INTERIOR_CORE','structure')
    box('MMU_Stair_'+label+'_MidLanding',(8.5,16.7,low+rise-.1),(1.4,4.5,.2),'INTERIOR_CORE','passage',True,.04)
    for suffix,z in [('Lower',low),('Upper',high)]:
        box('MMU_Stair_'+label+'_'+suffix+'Landing',(-.8,16.7,z-.1),(2.2,4.5,.2),'INTERIOR_CORE','passage',True,.04)
        box('MMU_Stair_'+label+'_'+suffix+'Approach',(-.8,9.9,z+.04),(1.5,9.2,.08),'INTERIOR_CORE','passage',True,.025)
    stair_manifest.append({'connection':label,'low':low,'high':high,'risers_per_flight':count,'riser':rise/count,'tread':dx,'flight_width':1.65})

# Empty chambers are cut inside existing exterior masses; exterior glazing remains.
obs=cutter('MMU_Cutter_ObservationRoom',(-99,0,49),(60,30,10),False)
passage=cutter('MMU_Cutter_ObservationPassage',(-34,0,46.2),(84,4.4,4.4),False)
for name in ['MMU_Canopy','MMU_MainHull','MMU_UpperPassenger','MMU_ForwardUpperHull']:
    difference(bpy.data.objects[name],obs);difference(bpy.data.objects[name],passage)
box('MMU_ObservationFloor',(-99,0,43.85),(58,29,.3),'INTERIOR_UPPER','research',False,.15)
box('MMU_ObservationConnector',(-34,0,43.9),(84,4,.2),'INTERIOR_UPPER','passage',False,.06)
box('MMU_ObservationLiftLink',(5,3.5,43.9),(4,7,.2),'INTERIOR_UPPER','passage',True,.05)
for i,x in enumerate([-119,-109,-99,-89,-79]):
    box('MMU_ObservationConsole_%02d'%i,(x,11,45),(3,1.2,2),'INTERIOR_UPPER','storage',True,.2)
    box('MMU_ObservationDisplay_%02d'%i,(x,10.32,45.6),(2.6,.12,.8),'INTERIOR_UPPER','screen',True,.05)

# Upper lift exit connects to a short bridge lift within the command tower.
upper_cut=cutter('MMU_Cutter_UpperPassage',(38,0,59.6),(72,4.6,3.5),False)
bridge_cut=cutter('MMU_Cutter_BridgeLift',(70,0,66),(4,4,21),False)
bridge_room=cutter('MMU_Cutter_CommandRoom',(73,0,76),(22,17,4),False)
for name in ['MMU_UpperPassenger','MMU_PassengerRoof','MMU_CommandTower','MMU_CommandBridge']:
    for cut in [upper_cut,bridge_cut,bridge_room]:difference(bpy.data.objects[name],cut)
box('MMU_UpperConnector',(38,0,57.9),(72,4,.2),'INTERIOR_UPPER','passage',False,.05)
box('MMU_UpperLiftLink',(5,3.5,57.9),(4,7,.2),'INTERIOR_UPPER','passage',True,.05)
bridge_floor=box('MMU_CommandInteriorFloor',(73,0,73.85),(21,16,.3),'INTERIOR_UPPER','systems',False,.1)
difference(bridge_floor,bridge_cut)
for x in [68.1,71.9]:
    for y in [-1.9,1.9]:beam('MMU_BridgeLift_Guide_%s_%s'%(x,y),(x,y,58),(x,y,76),.12,'INTERIOR_UPPER','structure',False)
box('MMU_BridgeLift_Car',(70,0,58.1),(3.6,3.6,.2),'INTERIOR_UPPER','passage',False,.06)
for x in [66,74,80]:
    box('MMU_CommandConsole_'+str(x),(x,5,74.7),(3,1.2,1.4),'INTERIOR_UPPER','storage',True,.13)
    box('MMU_CommandScreen_'+str(x),(x,4.3,75.2),(2.6,.12,.7),'INTERIOR_UPPER','screen',True,.04)
for deck,_,_,_ in deck_specs:deck_objects[deck]=list(COL['INTERIOR_'+deck].objects)
scene['stage']='STEP 7 / vertical circulation and upper interior connections'
scene['circulation']='C-B-A switchback stairs; static lifts C/B/A/OBS/UPPER and upper-to-command; no animation'
(ROOT/'output'/'circulation.json').write_text(json.dumps({'stairs':stair_manifest,'main_lift_levels':[24,29.5,36.5,44,58],'bridge_lift_levels':[58,74],'observation_floor':44,'bridge_floor':74,'limitations':['Static lift cars, no animation','No engineering or egress certification','Exterior glass remains opaque preview geometry']},indent=2),encoding='utf-8')

