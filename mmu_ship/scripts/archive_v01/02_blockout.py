"""Silhouette geometry only; run via 01_scene_setup.py."""
loft('MMU_MainHull',[(-159,9,24,37),(-151,18,21,43),(-125,23,20,44),(-65,25,20,45),(0,26,20,47),(64,26,20,48),(110,24,24,47),(150,18,31,48),(160,10,36,44)])
loft('MMU_ForwardUpperHull',[(-160,8,58,63),(-153,17,59,66),(-102,23,58,65),(-88,23,56,60),(-35,24,55,59),(12,23,52,59),(37,21,49,57)])
loft('MMU_Canopy',[(-153,13,56,59),(-142,19,49,59),(-133,20,43,59),(-125,21,42,58),(-77,23,42,57),(-61,23,49,57),(-30,22,53,56)],mat='glass',bevel=.5)
loft('MMU_CanopyLowerSill',[(-135,19,41,43),(-125,22,40,43),(-77,24,40,43),(-60,24,47,50),(-29,23,51,54)])
loft('MMU_UpperPassenger',[(-46,17,47,55),(-22,20,47,62),(12,20,47,66),(50,19,47,66),(77,17,47,60),(99,15,47,57)],'SUPERSTRUCTURE')
loft('MMU_PassengerRoof',[(-18,16,61,64),(-7,17,63,69),(38,16,63,69),(50,15,61,66)],'SUPERSTRUCTURE')
loft('MMU_CommandTower',[(48,12,45,61),(57,12,45, 74),(65,11,45,79),(79,10,45,78),(85,9,45,72)],'SUPERSTRUCTURE')
loft('MMU_CommandBridge',[(59,12,73,78),(65,14,73,80),(82,14,73,79),(87,10,73,77)],'SUPERSTRUCTURE')
loft('MMU_TowerCrown',[(65,6,79,82),(69,7,79,84),(77,6,79,84),(80,5,79,82)],'SUPERSTRUCTURE')
box('MMU_TowerSensorMast',(72,0,84.7),(2,2,2.6),'SUPERSTRUCTURE',bevel=0)
loft('MMU_AftServiceDeck',[(78,17,61,65),(97,22,61,65),(118,19,61,64),(130,9,62,63)],'SUPERSTRUCTURE')
loft('MMU_EngineHousing',[(84,22,23,48),(99,27,24,52),(124,26,29,52),(150,20,35,51),(160,10,37,46)],'ENGINE')
loft('MMU_AftShoulder',[(83,20,43,49),(94,25,43,61),(110,24,43,61),(117,22,43,55)],'ENGINE')
eng=tube('MMU_Engine_L_Mirrored_R',119,153,17,26,10)
cut=tube('MMU_Cutter_Exhaust',145,156,17,26,7,mirror=True)
cut.hide_render=True;cut.display_type='WIRE'
mod=eng.modifiers.new('Recessed exhaust / live Boolean','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cut
COL['ENGINE'].objects.unlink(cut);COL['DETAIL'].objects.link(cut)
cut.hide_set(True)
tube('MMU_Engine_Center',123,156,0,36,7,mirror=False)
bow=tube('MMU_BowIntake',-160,-141,0,30,10,'HULL','structure',False)
cut2=tube('MMU_Cutter_BowIntake',-163,-155,0,30,7,'DETAIL','engine',False)
cut2.hide_render=True;cut2.display_type='WIRE';cut2.hide_set(True)
mod=bow.modifiers.new('Bow intake recess / live Boolean','BOOLEAN');mod.object=cut2;mod.operation='DIFFERENCE'
loft('MMU_LowerKeel',[(-96,12,15,21),(-83,17,12,21),(-53,18,13,21),(-45,18,18,21),(4,14,12,20),(55,14,12,21),(90,12,19,26)],mat='structure')
for i,x in enumerate([-28,-11,6,23,40,57,74]):
    # open U-shaped frame across lower hull; positive Y half + live mirror
    pts=[(x-5,25,25),(x+1,27,19),(x+5,22,12),(x+3,12,10),(x,0,10)]
    for j in range(4):beam('MMU_LowerRib_%02d_%d'%(i+1,j+1),pts[j],pts[j+1],2.5,'HULL')
for label,x in [('Forward',-117),('Aft',93)]:
    beam('MMU_Landing_'+label+'_Upper',(x,18,24),(x+4,24,10),3.7,'LANDING_GEAR')
    beam('MMU_Landing_'+label+'_Strut',(x+4,24,10),(x+8,34,1.5),2,'LANDING_GEAR')
    box('MMU_Landing_'+label+'_Foot',(x+8,34,0.75),(7,4,1.5),'LANDING_GEAR','structure',True,0)

