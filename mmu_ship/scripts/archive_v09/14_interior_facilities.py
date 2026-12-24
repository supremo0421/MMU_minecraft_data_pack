"""STEP 6: representative room subdivisions and facilities, not final interiors."""
MAT['furniture']=material('Interior / furniture ivory',(.77,.78,.72))
MAT['cushion']=material('Interior / cushion blue',(.24,.36,.43))
MAT['screen']=material('Interior / display blue',(.11,.36,.48))
MAT['storage']=material('Interior / equipment grey',(.35,.39,.42))
facility_manifest=[]
def part(name,x,y,z,size,mat='furniture'):
    ob=box(name,(x,y,z),size,col,mat,True,.065)
    ob['facility']=unit;ob['room_zone']=zone_id
    return ob
def desk(name,x,y,z):
    part(name+'_Top',x,y,z+1.0,(3.6,1.5,.18))
    for dx in [-1.3,1.3]:part(name+'_Pedestal_'+str(dx),x+dx,y,z+.48,(.7,1.2,.96),'storage')
    part(name+'_Display',x,y+.4,z+1.5,(1.2,.15,.7),'screen')
    part(name+'_Seat',x,y-1.1,z+.58,(.85,.8,.2),'cushion')
    part(name+'_SeatBase',x,y-1.1,z+.28,(.38,.38,.5),'storage')
def bed(name,x,y,z,medical=False):
    part(name+'_Base',x,y,z+.4,(2.4,1.3,.6),'storage')
    part(name+'_Mattress',x,y,z+.8,(2.3,1.2,.25),'furniture' if medical else 'cushion')
    part(name+'_Pillow',x-.75,y,z+.99,(.55,1.05,.16))
    if medical:
        part(name+'_MonitorStand',x-1.5,y+.6,z+.8,(.18,.18,1.6),'storage')
        part(name+'_Monitor',x-1.5,y+.6,z+1.65,(.8,.18,.55),'screen')
def cabinet(name,x,y,z,width=2):
    part(name+'_Body',x,y,z+1.25,(width,1.1,2.5),'storage')
    part(name+'_Door',x,y-.58,z+1.25,(width-.12,.12,2.3),'furniture')
    part(name+'_Handle',x+.45,y-.68,z+1.25,(.08,.1,.45),'structure')

for zi,entry in enumerate(room_manifest):
    deck=entry['deck'];use=entry['use'];col='INTERIOR_'+deck
    x0,x1=entry['x_range'];y0,y1=entry['y_range_positive'];z=entry['floor_z']+.2
    mid=(x0+x1)/2;zone_id='%s_%02d_%s'%(deck,zi,use)
    # Clear internal circulation band y=4..7 connects every subroom to the zone door.
    if use in ['Crew','Habitat','Medical','Research']:
        cells=4 if use in ['Crew','Habitat'] else 2
        cell_width=(x1-x0)/cells
        for k in range(cells):
            a=x0+k*cell_width;b=a+cell_width;cx=(a+b)/2
            unit=zone_id+'_Room_%02d'%k
            if k>0:part(unit+'_Partition',a,(7+y1)/2,z+1.5,(.18,y1-7,3),'wall')
            for side,p,q in [('L',a+.2,cx-.85),('R',cx+.85,b-.2)]:
                part(unit+'_EntryWall_'+side,(p+q)/2,7,z+1.5,(q-p,.18,3),'wall')
            facility_manifest.append({'id':unit,'deck':deck,'use':use,'mirrored':True,'zone':zone_id})
            if use in ['Crew','Habitat']:
                bed(unit+'_Bed',cx-1.8,9,z)
                cabinet(unit+'_Locker',cx+2,y1-1,z,1.2)
                # Small personal worktop inside each cabin.
                part(unit+'_Worktop',cx+1.8,9,z+.85,(1.3,1.3,.15))
                part(unit+'_WorktopSupport',cx+1.8,9,z+.4,(.6,.8,.8),'storage')
            elif use=='Medical':
                for dx in [-3.5,3.5]:bed(unit+'_Bed_'+str(dx),cx+dx,10,z,True)
                cabinet(unit+'_Supplies',cx,y1-1,z,2.5)
            else:
                for dx in [-4,4]:desk(unit+'_Lab_'+str(dx),cx+dx,10,z)
                cabinet(unit+'_Instrument',cx,y1-1,z,3)
    else:
        unit=zone_id+'_Facilities'
        facility_manifest.append({'id':unit,'deck':deck,'use':use,'mirrored':True,'zone':zone_id})
        xs=[x0+5,x0+12,x1-12,x1-5] if x1-x0>25 else [mid]
        for k,x in enumerate(xs):
            name=unit+'_%02d'%k
            if use=='Cargo':
                part(name+'_Pallet',x,9,z+.15,(4.4,3.6,.3),'structure')
                part(name+'_Container',x,9,z+1.55,(4,3.2,2.5),'cargo')
                part(name+'_Latch',x,7.34,z+1.4,(.3,.15,1.3),'storage')
            elif use in ['Workshop','Engineering']:
                if y1>=11:desk(name+'_Workbench',x,9.5,z)
                else:
                    part(name+'_PowerCabinet',x,7.8,z+1.3,(3,1.5,2.6),'storage')
                    part(name+'_ControlFace',x,6.98,z+1.5,(2.5,.12,1.2),'screen')
            elif use in ['Systems','LifeSupport']:
                cabinet(name+'_Rack',x,10,z,3)
                part(name+'_StatusPanel',x,9.3,z+1.65,(2.5,.12,.65),'screen')
                if use=='LifeSupport':part(name+'_FilterUnit',x,y1-2,z+1.2,(3,2,2.4),'medical')
            elif use=='Commons':
                part(name+'_Table',x,10,z+.85,(3.6,2,.18))
                part(name+'_TableBase',x,10,z+.4,(.8,.8,.8),'storage')
                for dy in [-1.6,1.6]:
                    part(name+'_Bench_'+str(dy),x,10+dy,z+.55,(3.6,.7,.3),'cushion')
                    part(name+'_BenchBase_'+str(dy),x,10+dy,z+.25,(3,.5,.4),'storage')

# Raise outer partitions to match room door walls, without adding ceilings.
for deck,_,_,_ in deck_specs:
    for ob in COL['INTERIOR_'+deck].objects:
        if '_Bay_' in ob.name:
            level=next(d[1] for d in deck_specs if d[0]==deck)
            for v in ob.data.vertices:v.co.z=level+(v.co.z-level)*3/1.7
    deck_objects[deck]=list(COL['INTERIOR_'+deck].objects)
scene['stage']='STEP 6 / room subdivisions and representative interior facilities'
scene['interiors']='Furnished draft rooms, open ceilings, lift placeholder; not final interiors.'
scene['facility_units_both_sides']=len(facility_manifest)*2
(ROOT/'output'/'interior_facilities.json').write_text(json.dumps({'units':facility_manifest,'unit_count_both_sides':len(facility_manifest)*2,'corridor_clear_y':[-3,3],'internal_room_passage_y_positive':[4,7],'limitations':['Ceilings omitted','Doors shown as openings','Lift openings and stairs still deferred','Furniture is schematic, not final assets']},indent=2),encoding='utf-8')
