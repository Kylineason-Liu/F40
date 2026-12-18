"""Use the same milled selector gate and instrument finishes as the motion rig."""
from pathlib import Path
import sys
import bpy,forge
sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
from finishes import special_surfaces
from cabin import textiles,clocks,gate
def install(scene):
    from coachwork import legend_wrap
    legend_wrap(scene)
    for ob in list(scene.objects):
        if ob.type not in ('MESH','CURVE') or not ob.users_collection:continue
        if ob.users_collection[0].name.startswith('07'):
            special_surfaces(ob.data,ob)
    textiles()
    clocks()
    gate(bpy.data.collections['07b · Cockpit   /   instruments'],forge.master)
    for im in bpy.data.images:
        if im.source!='FILE' or im.packed_file or not im.filepath:continue
        f=Path(bpy.path.abspath(im.filepath))
        if f.parent.name=='Stock' and f.is_file():
            im.pack()
            im.filepath='//Stock/'+f.name
