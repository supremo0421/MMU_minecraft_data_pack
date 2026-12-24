"""STEP 2: continuous surfaces, deck edge masses and propulsion transitions.
No interiors, small panels, text or furniture. Runs via 01_scene_setup.py.
"""
import bmesh
def remove(name):
    ob=bpy.data.objects.get(name)
    if ob:bpy.data.objects.remove(ob,do_unlink=True)

# Monotone cubic interpolation avoids overshoot beyond dimension stations.
def dense_stations(rows, count=4):
    out=[]
    def slope(i,k):
        if i==0:return (rows[1][k]-rows[0][k])/(rows[1][0]-rows[0][0])
        if i==len(rows)-1:return (rows[i][k]-rows[i-1][k])/(rows[i][0]-rows[i-1][0])
        a=(rows[i][k]-rows[i-1][k])/(rows[i][0]-rows[i-1][0])
        b=(rows[i+1][k]-rows[i][k])/(rows[i+1][0]-rows[i][0])
        return 0 if a*b<=0 else 2*a*b/(a+b)
    for i in range(len(rows)-1):
        a,b=rows[i:i+2];h=b[0]-a[0]
        for j in range(count):
            t=j/count;t2=t*t;t3=t2*t
            out.append([a[0]+h*t]+[(2*t3-3*t2+1)*a[k]+(t3-2*t2+t)*h*slope(i,k)+(-2*t3+3*t2)*b[k]+(t3-t2)*h*slope(i+1,k) for k in range(1,4)])
    return out+[rows[-1]]

def fair_surface(name,rows,mat='hull',col='HULL'):
    old=bpy.data.objects.get(name)
    booleans=[(m.name,m.object) for m in old.modifiers if m.type=='BOOLEAN'] if old else []
    remove(name)
    rows=dense_stations(rows)
    # Superellipse gives broad deck crowns without the boxy rectangular shoulders.
    verts=[];n=19
    for x,w,lo,hi in rows:
        for j in range(n):
            t=math.pi*j/(n-1)
            y=w*max(0,math.sin(t))**.72
            zz=math.copysign(abs(math.cos(t))**.72,math.cos(t))
            verts.append((x,y,(lo+hi)/2-(hi-lo)*zz/2))
    faces=[tuple(reversed(range(n)))]
    for i in range(len(rows)-1):
        for j in range(n-1):faces.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
    faces.append(tuple((len(rows)-1)*n+j for j in range(n)))
    ob=mesh_obj(name,verts,faces,col,mat,True,.12)
    # Recalculate winding consistently before exact Boolean evaluation.
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
    for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
    for label,cutter in booleans:
        m=ob.modifiers.new(label,'BOOLEAN');m.operation='DIFFERENCE';m.object=cutter
    return ob

fair_surface('MMU_MainHull',[(-160,10,24,35),(-156,17,22,39),(-147,25,20,42),(-132,30,19,43),(-108,33,19,43),(-68,35,19,44),(-25,36,20,45),(25,36,21,46),(66,35,22,46),(99,32,25,47),(130,26,31,48),(154,17,35,48),(160,10,38,44)])
fair_surface('MMU_ForwardUpperHull',[(-160,9,59,63),(-158,15,60,65),(-152,24,60,66),(-142,28,60,66.5),(-113,30,59,66),(-100,31,58,64),(-90,32,57,61),(-56,33,56,60),(-16,33,55,60),(27,30,53,59)])
fair_surface('MMU_Canopy',[(-154,19,57,60),(-151,24,54,60),(-145,26,50,60),(-139,27,46,60),(-135,27,43,60),(-132,27,42,60),(-122,28,41.5,59.5),(-104,30,41.5,59),(-84,31,42,58),(-74,31,44,58),(-63,31,49,57),(-48,31,53,57),(-26,30,54,56)],'glass')

# Broad deck bands articulate the exterior without pretending to model interiors.
rounded('MMU_Deck_B_Perimeter',[(-148,25,30,31),(-130,31,30,31),(-90,34,30,31),(-24,36,31,32),(40,36,32,33),(83,34,34,35),(110,30,37,38)],mat='structure',bevel=.18)
rounded('MMU_Deck_A_Perimeter',[(-133,29,41,42),(-100,34,41,42),(-65,35,42,43),(-20,36,43,44),(42,36,44,45),(79,34,45,46),(104,31,46,47)],mat='hull',bevel=.2)
rounded('MMU_LowerHullRail',[(-142,25,21,23),(-124,31,19,21),(-93,34,19,21),(-48,35,20,22),(-29,36,21,23)],mat='hull',bevel=.35)
rounded('MMU_ForwardBridgeTerrace',[(-73,30,43,45),(-58,31,48,50),(-32,30,48,50),(-20,29,53,55),(12,28,54,56),(48,26,55,57)],'SUPERSTRUCTURE',bevel=.35)
rounded('MMU_PassengerClerestory',[(-9,24.1,63,65),(1,24.1,64,67),(29,22.6,64,67),(39,22,63,66)],'SUPERSTRUCTURE','glass',.15)
rounded('MMU_PassengerRoofEave',[(-12,25,66,67),(-2,25,67,69),(29,23.5,67,69),(42,22.5,65,67)],'SUPERSTRUCTURE',bevel=.4)
rounded('MMU_CommandVisor',[ (60,13,75,77),(65,15.9,75,78),(77,15.5,75,78),(85,12.5,75,77)],'SUPERSTRUCTURE','glass',.18)
rounded('MMU_CommandRoofLip',[(58,12,78,79),(65,16,78,80.5),(78,16,78,80.5),(88,10,78,79)],'SUPERSTRUCTURE',bevel=.4)

# Concentric shell transitions on the engines: broad forms, not turbine detail.
def annular(name,x0,x1,y,z,outer,inner,mirror=True):
    n=48;v=[]
    for x,r in [(x0,outer*.96),(x1,outer),(x1,inner),(x0,inner)]:
        for j in range(n):
            a=2*math.pi*j/n;v.append((x,y+r*math.cos(a),z+r*math.sin(a)))
    f=[]
    for k in range(4):
        for j in range(n):f.append((k*n+j,k*n+(j+1)%n,((k+1)%4)*n+(j+1)%n,((k+1)%4)*n+j))
    ob=mesh_obj(name,v,f,'ENGINE','structure',mirror,.15)
    for p in ob.data.polygons:p.use_smooth=True
    return ob
for label,y,z,mir in [('Pair',14,24,True),('Center',0,45,False)]:
    annular('MMU_Engine_'+label+'_NozzleLip',159,162,y,z,11.2,8.4,mir)
    annular('MMU_Engine_'+label+'_MountCollar',119,124,y,z,11.5,10.5,mir)
    annular('MMU_Engine_'+label+'_CompressionBand',139,142,y,z,11.35,10.7,mir)
annular('MMU_BowIntake_Rim',-160,-157,0,30,10.5,7.5,False)
ob=bpy.data.objects['MMU_BowIntake_Rim'];COL['ENGINE'].objects.unlink(ob);COL['HULL'].objects.link(ob)
fair_surface('MMU_EngineHousing',[(87,27,30,50),(102,32,30,52),(129,28,34,52),(150,21,38,52),(160,10,41,48)],col='ENGINE')

# Widen the visible rib faces and add sweep in side view while keeping symmetry.
for ob in list(root.children):
    if ob.name.startswith('MMU_LowerRib_'):
        center=sum(v.co.x for v in ob.data.vertices)/len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co.x=center+(v.co.x-center)*1.35
        for p in ob.data.polygons:p.use_smooth=True
        ob.modifiers.get('Blockout edge radius').width=.35

scene['stage']='STEP 2 / exterior form refinement; interiors deferred'

# Fit the mid-deck belt to the actual curved hull, avoiding coplanar surfaces.
remove('MMU_Deck_B_Perimeter')
stations=dense_stations([(-147,25,20,42),(-132,30,19,43),(-108,33,19,43),(-68,35,19,44),(-25,36,20,45),(25,36,21,46),(66,35,22,46),(99,32,25,47),(110,30,27,47)],4)
verts=[]
for x,w,lo,hi in stations:
    z=(lo+hi)/2
    for dz,offset in [(-.55,.12),(-.55,.4),(.55,.4),(.55,.12)]:
        u=abs(2*(z+dz-(lo+hi)/2)/(hi-lo))
        y=w*(1-u**(2/.72))**(.72/2)
        verts.append((x,y+offset,z+dz))
faces=[(3,2,1,0),tuple((len(stations)-1)*4+j for j in range(4))]
for i in range(len(stations)-1):
    for j in range(4):faces.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
mesh_obj('MMU_Deck_B_Perimeter',verts,faces,'HULL','structure',True,.05)
remove('MMU_CommandVisor')
bridge=bpy.data.objects['MMU_CommandBridge'];bridge.data.materials.clear();bridge.data.materials.append(MAT['glass'])
remove('MMU_PassengerClerestory')
passenger=bpy.data.objects['MMU_PassengerRoof'];passenger.data.materials.clear();passenger.data.materials.append(MAT['glass'])

