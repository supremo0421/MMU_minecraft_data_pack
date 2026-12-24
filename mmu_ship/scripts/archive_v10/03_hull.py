"""Rounded low-poly station lofts. Positive Y half, live Mirror + Bevel."""
def rounded(name, sections, col='HULL',mat='hull',bevel=.25):
    verts=[]
    # Flattened crown and keel, bowed shoulders; editable 10-point half section.
    profile=[(0,0),(.5,0),(.82,.08),(.96,.23),(1,.42),(1,.62),(.94,.8),(.8,.94),(.5,1),(0,1)]
    for x,w,lo,hi in sections:
        verts.extend((x,y*w,lo+z*(hi-lo)) for y,z in profile)
    n=len(profile);faces=[tuple(reversed(range(n)))]
    for s in range(len(sections)-1):
        for j in range(n-1):faces.append((s*n+j,s*n+j+1,(s+1)*n+j+1,(s+1)*n+j))
    faces.append(tuple((len(sections)-1)*n+j for j in range(n)))
    return mesh_obj(name,verts,faces,col,mat,True,bevel)
rounded('MMU_MainHull',[(-160,10,24,35),(-156,17,22,39),(-147,25,20,42),(-132,30,19,43),(-108,33,19,43),(-68,35,19,44),(-25,36,20,45),(25,36,21,46),(66,35,22,46),(99,32,25,47),(130,26,31,48),(154,17,35,48),(160,10,38,44)])
rounded('MMU_ForwardUpperHull',[(-160,9,59,63),(-158,15,60,65),(-152,24,60,66),(-142,28,60,66.5),(-113,30,59,66),(-100,31,58,64),(-90,32,57,61),(-56,33,56,60),(-16,33,55,60),(27,30,53,59)])
rounded('MMU_Canopy',[(-154,19,57,60),(-151,24,54,60),(-145,26,50,60),(-139,27,46,60),(-135,27,43,60),(-132,27,42,60),(-122,28,41.5,59.5),(-104,30,41.5,59),(-84,31,42,58),(-74,31,44,58),(-63,31,49,57),(-48,31,53,57),(-26,30,54,56)],mat='glass',bevel=.35)
rounded('MMU_CanopyLowerSill',[(-138,26,41,43),(-131,28,40,43),(-108,31,40,43),(-84,32,40,43),(-74,32,42,45),(-62,32,47,50),(-46,32,51,54)],bevel=.3)
rounded('MMU_LowerKeel',[(-102,16,16,21),(-86,22,12,21),(-59,23,13,21),(-48,22,18,22)])
bow=tube('MMU_BowIntake',-160,-141,0,30,10,'HULL','structure',False)
cut=tube('MMU_Cutter_BowIntake',-164,-151,0,30,7.5,'DETAIL','engine',False)
cut.hide_render=True;cut.display_type='WIRE';cut.hide_set(True)
m=bow.modifiers.new('Intake recess','BOOLEAN');m.operation='DIFFERENCE';m.object=cut
# Also remove the obstructing hull surface behind the intake ring.
m=bpy.data.objects['MMU_MainHull'].modifiers.new('Intake opening','BOOLEAN');m.operation='DIFFERENCE';m.object=cut
