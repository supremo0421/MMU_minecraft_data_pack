"""STEP 9: shared physically based material setup, keeps viewport ID colors."""
import bpy
for mat in bpy.data.materials:
    if mat.name=='MMU_Glass_Transmission':continue
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if not bs:continue
    name=mat.name.lower();color=mat.diffuse_color
    bs.inputs['Base Color'].default_value=color
    metallic=.0;rough=.45
    if any(k in name for k in ['graphite','engineering','equipment grey','recessed frame','cavity']):metallic=.7;rough=.32
    elif any(k in name for k in ['alloy','structural','storage']):metallic=.8;rough=.3
    elif any(k in name for k in ['ivory','armor','panel','ceiling','partition','door']):metallic=.15;rough=.3
    elif 'cushion' in name:rough=.8
    bs.inputs['Metallic'].default_value=metallic;bs.inputs['Roughness'].default_value=rough
    if 'display blue' in name or 'core blue' in name:
        bs.inputs['Emission Color'].default_value=(.09,.48,.8,1)
        bs.inputs['Emission Strength'].default_value=2.5 if 'core blue' in name else .45
for ob in bpy.data.objects:
    if ob.type=='MESH' and ob.data.materials:ob.color=ob.data.materials[0].diffuse_color
