# Keep discrete optical and metal surfaces in the film proxy, even after
# consolidation. The studio model and the dimensions of its exterior stay intact.
alternate={}
def special_surfaces(me,ob):
    n=ob.name
    for test,kind in [
            (('Instrument • scale','Graduations','Scale • key','Gauge legend','Dial • scale key','Totalizer'),'Print'),
            (('Gauge centre','Dial • face','Dial • counter window'),'Gauge graphite'),
            (('Dial • bezel','Dial • seal','Gauge • case'),'Bezel'),
            (('Dial • mineral glass',),'Sapphire'),
            (('Pointer',),'Needle'),
            (('Momo • spoke','Steering boss','Horn surround'),'Wheel alloy'),
            (('Gear knob',),'Black resin'),
            (('Selector • chrome stem',),'Gear stalk'),
            (('Key • fob','Horn • yellow emblem'),'Sulphur'),
            (('Centre tunnel',),'Felt'),
            (('Dash • flocked shelf','Instrument • coaming','Instrument • backplate','Facia','Glove box','Dashboard • perimeter binding','Cabin • dashboard lining'),'Nap')]:
        if not n.startswith(test): continue
        mat=me.materials[0] if len(me.materials) else None
        if not mat:continue
        if mat.name=='Strada • '+kind:
            alternate[kind]=mat
            return
        if n.startswith('Glove box • gasket'):continue
        if kind not in alternate:
            m=mat.copy();m.name='Strada • '+kind
            alternate[kind]=m
        me.materials[0]=alternate[kind]
        return
