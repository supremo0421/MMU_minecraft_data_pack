"""STEP 1 uses flat ID colors only. No production materials or glass shader."""
for ob in root.children:
    if ob.type=='MESH' and ob.data.materials:
        ob.color=ob.data.materials[0].diffuse_color
