"""STEP 5: unfurnished three-deck spatial blockout."""
for name in ['INTERIOR_A','INTERIOR_B','INTERIOR_C','INTERIOR_CORE']:
    c=bpy.data.collections.new('MMU_'+name);scene.collection.children.link(c);COL[name]=c
for name,color in [('research',(.26,.49,.61)),('medical',(.3,.6,.56)),('habitat',(.45,.59,.38)),('systems',(.35,.44,.5)),('cargo',(.65,.49,.25)),('maintenance',(.64,.59,.43)),('passage',(.74,.75,.7)),('wall',(.57,.62,.65))]:
    MAT[name]=material('Interior / '+name,color)
deck_objects={};room_manifest=[]
deck_specs=[('C',24,['Cargo','Cargo','Workshop','Workshop','Engineering'],['cargo','cargo','maintenance','maintenance','systems']),('B',29.5,['LifeSupport','Systems','Commons','Commons','Habitat'],['systems','systems','habitat','habitat','habitat']),('A',36.5,['Research','Research','Medical','Crew','Crew'],['research','research','medical','habitat','habitat'])]
bays=[(-124,-86),(-82,-44),(-40,-2),(10,46),(50,84)]
for deck,z,labels,mats in deck_specs:
    col='INTERIOR_'+deck
    sections=[(-130,12),(-120,18),(-90,21),(-40,22),(40,22),(86,19),(92,15)] if deck!='C' else [(-130,11),(-120,15),(-90,18),(-40,18),(40,16),(62,12),(66,8)]
    rounded('MMU_Deck_'+deck+'_Floor',[(x,w,z-.35,z) for x,w in sections],col,'structure',.1)
    box('MMU_Deck_'+deck+'_MainPassage',(-30 if deck=='C' else -17,0,z+.06),(190 if deck=='C' else 216,6,.12),col,'passage',False,.05)
    for i,((x0,x1),label,mat) in enumerate(zip(bays,labels,mats)):
        y0=4;y1=14 if i==0 else 17 if i<4 else 15
        if deck=='C':
            y1=12 if i<4 else 9
            if i==4:x1=62
        room=box('MMU_'+deck+'_'+label+'_Zone_%02d'%i,((x0+x1)/2,(y0+y1)/2,z+.1),(x1-x0,y1-y0,.16),col,mat,True,.08)
        room['use']=label;room['deck']=deck;room['blockout_only']=True
        for side,x in [('Front',x0),('Rear',x1)]:
            box('MMU_'+deck+'_Bay_%02d_'%i+side,(x,(y0+y1)/2,z+.85),(.24,y1-y0,1.7),col,'wall',True,.035)
        box('MMU_'+deck+'_Bay_%02d_Back'%i,((x0+x1)/2,y1,z+.85),(x1-x0,.24,1.7),col,'wall',True,.035)
        middle=(x0+x1)/2
        for side,a,b in [('L',x0,middle-1.5),('R',middle+1.5,x1)]:
            box('MMU_'+deck+'_Bay_%02d_DoorWall_'%i+side,((a+b)/2,y0,z+.85),(b-a,.24,1.7),col,'wall',True,.035)
        room_manifest.append({'deck':deck,'use':label,'x_range':[x0,x1],'y_range_positive':[y0,y1],'mirrored':True,'door_clear_width_m':3,'floor_z':z})
    deck_objects[deck]=list(COL[col].objects)
for x in [2,8]:
    for y in [7,13]:
        beam('MMU_Lift_Post_%d_%d'%(x,y),(x,y,22.5),(x,y,42.5),.45,'INTERIOR_CORE','wall')
for deck,z,_,_ in deck_specs:
    box('MMU_Lift_'+deck+'_Landing',(5,10,z+.12),(6,6,.24),'INTERIOR_CORE','passage',True,.1)
    box('MMU_Lift_'+deck+'_CrossPassage',(5,5,z+.1),(6,4,.2),'INTERIOR_CORE','passage',True,.06)
scene['stage']='STEP 5 / three-deck interior spatial blockout'
scene['interiors']='A research/medical/crew; B systems/habitat; C cargo/workshop. Low partitions; unfurnished.'
scene['deck_floor_levels_m']='C 24, B 29.5, A 36.5 local; C shortened at aft to fit rising hull'
(ROOT/'output'/'interior_layout.json').write_text(json.dumps({'decks':3,'room_zones_both_sides':30,'corridor_width_m':6,'zones':room_manifest,'limitations':['Low partitions for blockout visualization','No furniture or cabin ceiling','Lift is a spatial placeholder, not rigged','Room usages can be asymmetrically refined later']},indent=2),encoding='utf-8')
