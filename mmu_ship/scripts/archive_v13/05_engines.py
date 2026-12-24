"""Three equal primary engines in triangular rear layout, per supplement 05."""
rounded('MMU_EngineHousing',[(87,27,30,50),(102,32,30,52),(129,28,34,52),(150,21,38,52),(160,10,41,48)],'ENGINE')
for name,y,z,mir in [('MMU_Engine_L_Mirrored_R',14,24,True),('MMU_Engine_Center',0,45,False)]:
    ob=tube(name,117,162,y,z,11,'ENGINE','engine',mir)
    cut=tube('MMU_Cutter_'+name,150,166,y,z,8.3,'DETAIL','engine',mir)
    cut.hide_render=True;cut.display_type='WIRE';cut.hide_set(True)
    m=ob.modifiers.new('Open nozzle recess','BOOLEAN');m.operation='DIFFERENCE';m.object=cut
    # Upper engine needs a housing opening as well.
    m=bpy.data.objects['MMU_EngineHousing'].modifiers.new('Nozzle clearance '+name,'BOOLEAN');m.operation='DIFFERENCE';m.object=cut


    m=bpy.data.objects['MMU_MainHull'].modifiers.new('Engine exit clearance '+name,'BOOLEAN');m.operation='DIFFERENCE';m.object=cut

