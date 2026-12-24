"""Seven continuous swept U-frame ribs with live symmetry, three landing legs."""
for i,x in enumerate([-29,-12,5,22,39,56,73]):
    verts=[];steps=12
    for j in range(steps+1):
        t=(math.pi/2)*j/steps
        y=34*math.cos(t);z=24-15*math.sin(t)
        sweep=8*math.sin(t)-4*math.sin(2*t)
        for dx,rad in [(-1.7,-1),(1.7,-1),(1.7,1),(-1.7,1)]:
            verts.append((x+sweep+dx,y+rad*math.cos(t),z-rad*math.sin(t)))
    faces=[(3,2,1,0),tuple(steps*4+j for j in range(4))]
    for k in range(steps):
        for j in range(4):faces.append((k*4+j,k*4+(j+1)%4,(k+1)*4+(j+1)%4,(k+1)*4+j))
    # Omit center cap so mirrored half joins without an internal face.
    faces.pop(1)
    mesh_obj('MMU_LowerRib_%02d'%(i+1),verts,faces,'HULL','structure',True,.25)
beam('MMU_LowerRunner',(-28,13,10),(81,13,10),1.6,'HULL')
beam('MMU_Landing_Forward',( -117,0,22),(-120,0,1.5),2.4,'LANDING_GEAR',mirror=False)
box('MMU_Landing_Forward_Foot',(-120,0,.75),(6,5,1.5),'LANDING_GEAR','structure',False,0)
beam('MMU_Landing_Aft_Upper',(96,24,25),(100,28,11),4,'LANDING_GEAR')
beam('MMU_Landing_Aft_Strut',(100,28,11),(105,32,1.5),2.3,'LANDING_GEAR')
box('MMU_Landing_Aft_Foot',(105,32,.75),(7,5,1.5),'LANDING_GEAR','structure',True,0)

