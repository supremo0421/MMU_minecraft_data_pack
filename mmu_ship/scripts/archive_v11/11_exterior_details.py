"""STEP 3. Surface-fitted windows, large armor panels and frame connections.
All dimensions in meters. No interior spaces are modeled in this step.
"""
MAT['panel']=material('Exterior / pale armor',(.76,.79,.8))
MAT['trim']=material('Exterior / recessed frame',(.105,.14,.16))
MAT['window']=material('Exterior / blue glazing',(.075,.24,.32))
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
targets={n:bpy.data.objects[n].evaluated_get(dg) for n in ['MMU_MainHull','MMU_Canopy','MMU_ForwardUpperHull','MMU_UpperPassenger','MMU_CommandTower','MMU_EngineHousing','MMU_CommandBridge','MMU_PassengerRoof']}
def fitted(name,target,x0,x1,z0,z1,mat='panel',offset=.12,steps=4,top=False):
    # Ray projection samples the actual evaluated surface, not an approximate width.
    ob=targets[target];v=[];f=[]
    for i in range(steps+1):
        x=x0+(x1-x0)*i/steps
        for j in range(steps+1):
            t=z0+(z1-z0)*j/steps
            origin=Vector((x,t,150)) if top else Vector((x,100,t))
            direction=Vector((0,0,-1)) if top else Vector((0,-1,0))
            hit,loc,normal,index=ob.ray_cast(origin,direction)
            if not hit:return None
            # Directional offset prevents opposite normals from burying overlays.
            loc-=direction*offset
            v.append(tuple(loc))
    n=steps+1
    for i in range(steps):
        for j in range(steps):
            a=i*n+j;f.append((a,a+n,a+n+1,a+1))
    obj=mesh_obj(name,v,f,'DETAIL',mat,True,0)
    m=obj.modifiers.new('Panel thickness / editable','SOLIDIFY');m.thickness=.08;m.offset=0
    m=obj.modifiers.new('Soft frame edges','BEVEL');m.width=.045;m.segments=2
    for p in obj.data.polygons:p.use_smooth=True
    return obj

# Two distinct deck rows. Individual framed windows, not painted stripe textures.
window_count=0
for row,z in [('Lower',27),('Upper',37)]:
    for i,x in enumerate(range(-124,80,9)):
        if row=='Lower' and x>62:continue
        frame=fitted('MMU_WindowFrame_'+row+'_%02d'%i,'MMU_MainHull',x,x+5.8,z-1.7,z+1.7,'trim',.18)
        glass=fitted('MMU_Window_'+row+'_%02d'%i,'MMU_MainHull',x+.4,x+5.4,z-1.3,z+1.3,'window',.3)
        if glass:window_count+=2

# Large lower armor plates and engineering service covers remain separate objects.
for i,(x0,x1) in enumerate([(-128,-110),(-108,-88),(-86,-65),(-63,-43),(-41,-21),(-19,1),(3,23),(25,45),(47,65)]):
    fitted('MMU_LowerArmor_%02d'%i,'MMU_MainHull',x0,x1,22.5,24.5,'panel',.19)
for i,x in enumerate([103,116,129,142]):
    fitted('MMU_AftServicePanel_%02d'%i,'MMU_EngineHousing',x,x+9,42,48,'panel',.22)
    fitted('MMU_AftServiceInset_%02d'%i,'MMU_EngineHousing',x+2,x+6,43.8,46.2,'trim',.35)

# Broad roof panels conform in plan rather than sitting as floating boxes.
for i,(x0,x1) in enumerate([(-144,-125),(-123,-104),(-101,-84),(-81,-62),(-59,-40),(-37,-18)]):
    fitted('MMU_ForwardRoofPanel_%02d'%i,'MMU_ForwardUpperHull',x0,x1,2,17,'panel',.15,top=True)

# Canopy stays panoramic; a few widely spaced structural mullions establish scale.
for i,x in enumerate([-127,-111,-95,-80]):
    fitted('MMU_CanopyMullion_%02d'%i,'MMU_Canopy',x,x+.65,44.5,57.5,'hull',.19,steps=8)
for i,x in enumerate([-5,5,15,25,35]):
    fitted('MMU_PassengerMullion_%02d'%i,'MMU_PassengerRoof',x,x+.5,63.5,66.5,'hull',.2,steps=6)
for i,x in enumerate([64,70,76,82]):
    fitted('MMU_CommandMullion_%02d'%i,'MMU_CommandBridge',x,x+.5,74.4,78,'hull',.2,steps=6)

# Visible longitudinal ties connect the U-ribs into a coherent external frame.
for index,(y,z) in enumerate([(26,15),(32,20)]):
    beam('MMU_RibLongitudinalTie_%02d'%index,(-29,y,z),(82,y,z),1.2,'HULL','structure')
for i,x in enumerate([-29,-12,5,22,39,56,73]):
    box('MMU_RibRootBracket_%02d'%i,(x,33,23),(5,3,4),'HULL','panel',True,.3)
beam('MMU_AftButtressLowerTie',(73,28,26),(109,24,31),2.4,'ENGINE','hull')
beam('MMU_AftEngineCradle',(107,25,31),(126,25,20),2.1,'ENGINE','structure')

# Landing attachment housings and lower sleeves, without rigging or animation.
box('MMU_LandingForwardSocket',(-117,0,21),(8,6,4),'LANDING_GEAR','panel',False,.5)
box('MMU_LandingAftSocket',(96,24,24),(9,6,6),'LANDING_GEAR','panel',True,.5)
beam('MMU_LandingAftSleeve',(100,28,11),(103,30.4,5.3),3.3,'LANDING_GEAR','panel')

scene['stage']='STEP 3 / exterior windows, panels and structural connections'
scene['paired_window_count']=window_count
scene['interiors']='Deferred; glazing is opaque exterior geometry'

