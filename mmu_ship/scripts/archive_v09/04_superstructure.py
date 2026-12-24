"""Stepped passenger masses and swept bridge; window detail deferred."""
rounded('MMU_UpperPassenger',[(-64,26,43,48),(-49,27,43,54),(-25,28,43,56),(-12,28,43,62),(20,27,44,63),(48,25,45,65),(82,23,46,61),(102,20,47,57)],'SUPERSTRUCTURE')
rounded('MMU_PassengerRoof',[(-16,24,60,62),(-6,24,62,67),(14,23,62,68),(37,22,62,68),(49,21,61,66)],'SUPERSTRUCTURE')
rounded('MMU_CommandTower',[(45,13,48,57),(52,14,47,62),(62,13,47,76),(73,12,47,78),(82,11,48,76),(86,10,49,69)],'SUPERSTRUCTURE')
rounded('MMU_CommandBridge',[(59,11,74,77),(62,15,73,79),(73,16,73,80),(83,14,74,79),(87,10,75,77)],'SUPERSTRUCTURE')
rounded('MMU_TowerCrown',[(65,5,79,82),(68,8,79,83.5),(76,7,79,83.5),(80,4,80,82)],'SUPERSTRUCTURE')
box('MMU_TowerSensorMast',(72,0,84.75),(2,2,2.5),'SUPERSTRUCTURE',bevel=0)
rounded('MMU_AftServiceDeck',[(79,20,60,63),(95,28,60,64),(111,27,60,63),(128,14,61,62),(137,5,61,61.8)],'SUPERSTRUCTURE')
# Swept side buttress is a mass, not a panel detail.
for side_name in ['MMU_AftShoulder']:
    verts=[(x,y,z) for y in [25,29] for x,z in [(73,23),(83,26),(104,61),(87,62),(79,39),(67,27)]]
    faces=[tuple(reversed(range(6))),tuple(range(6,12))]+[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]
    mesh_obj(side_name,verts,faces,'ENGINE','hull',True,.6)
