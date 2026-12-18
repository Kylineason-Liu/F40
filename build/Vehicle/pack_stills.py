"""Optional, pack a small set of rendered stills in Blender's image editor."""
from pathlib import Path
import os
import bpy

root = Path(__file__).resolve().parent
names = ('Poster', 'Tail', 'Strada', 'Sera', 'Workshop', 'Cabin', 'V8')
stills = []
for name in names:
    p = root / os.getenv('PACK_DIR','../../output/Views') / (name + '.png')
    if not p.is_file():
        continue
    im = bpy.data.images.load(str(p))
    im.name = 'F40   /   ' + name
    im.use_fake_user = True
    im.pack()
    im.filepath = '//../output/Views/' + p.name
    stills.append(im)
if stills:
    screen = bpy.data.screens.get('Rendering')
    if screen:
        for a in screen.areas:
            if a.type == 'IMAGE_EDITOR':
                a.spaces.active.image = stills[0]
    sc = bpy.context.scene
    file = root / os.getenv('SAVE', '../../assets/F40_Gallery.blend')
    if file.resolve() == Path(bpy.data.filepath).resolve():
        raise ValueError('Choose a new SAVE path.')
    bpy.ops.wm.save_as_mainfile(filepath=str(file), compress=True, relative_remap=False)
else:
    raise FileNotFoundError('Render the Views first.')
