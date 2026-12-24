"""STEP 4: fictional propulsion internals and external mechanical routing.
Exterior mechanical model, not an engineered or physically validated drive.
"""
MAT['hotmetal']=material('Mechanical / warm alloy',(.52,.32,.13))
MAT['cavity']=material('Mechanical / cavity graphite',(.035,.047,.055))
MAT['core']=material('Mechanical / core blue ID',(.12,.48,.65))

def revolve(name,profile,y,z,mat='engine',mirror=True,col='ENGINE',segments=48):
    # Closed meridian profile around X; allows real hollow tapered nozzles.
    v=[];f=[]
    for x,r in profile:
        for j in range(segments):
            a=2*math.pi*j/segments;v.append((x,y+r*math.cos(a),z+r*math.sin(a)))
    for k in range(len(profile)):
        for j in range(segments):
            f.append((k*segments+j,k*segments+(j+1)%segments,((k+1)%len(profile))*segments+(j+1)%segments,((k+1)%len(profile))*segments+j))
    ob=mesh_obj(name,v,f,col,mat,mirror,.065)
    for p in ob.data.polygons:p.use_smooth=True
    return ob

def radial_vanes(name,x0,x1,y,z,r0,r1,count,mat,mirror=True,col='ENGINE'):
    verts=[];faces=[]
    for i in range(count):
        a=2*math.pi*i/count
        base=len(verts)
        # Swept vane with finite thickness, combined as one editable mesh.
        for x,angle in [(x0,a),(x1,a+.14)]:
            for r,t in [(r0,-.035),(r1,-.035),(r1,.035),(r0,.035)]:
                verts.append((x,y+r*math.cos(angle+t),z+r*math.sin(angle+t)))
        faces.extend(tuple(base+j for j in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    return mesh_obj(name,verts,faces,col,mat,mirror,.045)

for label,y,z,mir in [('Pair',14,24,True),('Center',0,45,False)]:
    prefix='MMU_Drive_'+label
    revolve(prefix+'_NozzleLiner',[(150.6,5),(153,5.5),(158,7.4),(161.5,8.15),(161.5,7.8),(158,7.05),(153,5.1),(150.6,4.6)],y,z,'cavity',mir)
    revolve(prefix+'_ThroatRing',[(151,5),(152,5),(152,4.2),(151,4.2)],y,z,'hotmetal',mir)
    revolve(prefix+'_CoreHub',[(150.7,.05),(150.7,2.1),(152,2.6),(154,1.8),(154.5,.05)],y,z,'core',mir)
    radial_vanes(prefix+'_GuideVanes',151.5,154,y,z,2.5,5,16,'structure',mir)
    radial_vanes(prefix+'_NozzlePetals',156,161,y,z,7.7,8.02,24,'hotmetal',mir)
    radial_vanes(prefix+'_CoolingFins',125,138,y,z,10.9,11.55,24,'structure',mir)
    for j,x in enumerate([126,130,134,138]):
        revolve(prefix+'_CoolantBand_%02d'%j,[(x,11.25),(x+.65,11.25),(x+.65,10.95),(x,10.95)],y,z,'hotmetal',mir)

# Intake turbine is recessed behind the existing Boolean opening.
revolve('MMU_Intake_Liner',[(-159.3,7.4),(-153.1,6.8),(-152.1,6.8),(-158.8,7.1)],0,30,'cavity',False,'HULL')
revolve('MMU_Intake_CenterHub',[(-157.7,.04),(-156.7,1.8),(-153,2),(-152.6,.04)],0,30,'structure',False,'HULL')
radial_vanes('MMU_Intake_CompressorVanes',-157,-153.4,0,30,1.9,6.8,20,'engine',False,'HULL')
revolve('MMU_Intake_InnerRing',[(-158,6.9),(-157.5,6.9),(-157.5,6.6),(-158,6.6)],0,30,'hotmetal',False,'HULL')

def pipe(name,points,radius=.35,mat='hotmetal',mirror=True):
    # Finite swept polygonal tube. Bevel remains non-destructive.
    v=[];f=[];n=10
    for i,point in enumerate(points):
        p=Vector(point)
        tangent=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])
        tangent.normalize();axis=Vector((0,0,1))
        if abs(tangent.dot(axis))>.9:axis=Vector((0,1,0))
        u=tangent.cross(axis).normalized();w=tangent.cross(u).normalized()
        for j in range(n):
            a=2*math.pi*j/n;v.append(tuple(p+radius*(u*math.cos(a)+w*math.sin(a))))
    f=[tuple(reversed(range(n))),tuple((len(points)-1)*n+j for j in range(n))]
    for i in range(len(points)-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    ob=mesh_obj(name,v,f,'DETAIL',mat,mirror,.09)
    for p in ob.data.polygons:p.use_smooth=True
    return ob

for i,(y,z) in enumerate([(22,15.2),(25,16.7),(28,18.7)]):
    pipe('MMU_UtilityTrunk_%02d'%i,[(-39,y,21),(-34,y,z+1),(-28,y,z),(70,y,z),(80,y,z+3),(95,y,27)],.45 if i==0 else .32,'hotmetal' if i!=1 else 'structure')
for i,x in enumerate([-25,-8,9,26,43,60,77]):
    pipe('MMU_RibFeed_%02d'%i,[(x,25,16.8),(x,29,18.5),(x-2,31,21),(x-2,31,23)],.22,'structure')
    box('MMU_UtilityClamp_%02d'%i,(x,25,16.7),(1.1,1.5,1.7),'DETAIL','engine',True,.16)
for i,z in enumerate([30,33]):
    pipe('MMU_EngineFeed_%02d'%i,[(80,29,z),(90,29,z),(99,28,z-2),(107,26,z-2),(116,24,z-5),(125,24,z-5)],.45,'hotmetal')

# A few large junction units, sized to fit inside the exposed lower frame.
for i,x in enumerate([-16,20,56]):
    box('MMU_UtilityJunction_%02d'%i,(x,19,16.5),(8,4,4),'DETAIL','engine',True,.45)
    box('MMU_UtilityJunctionCover_%02d'%i,(x,21.1,16.5),(6,.3,2.5),'DETAIL','panel',True,.15)
scene['stage']='STEP 4 / propulsion internals and external mechanical systems'
scene['mechanical_scope']='3 recessed drives, bow intake, external trunks; no cabin interiors'

