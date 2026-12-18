"""Rebuild the four inspection scenes in a clean Blender session.
Example (macOS, launched from the project directory):
    /Applications/Blender.app/Contents/MacOS/Blender -b -Y ../../assets/Source/F40_Refined.blend --python-exit-code 1 -P build.py
Use SAVE=... for a different file name. No external Python installation is required.
"""
import bpy, os, sys, time
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import forge, materials, studio

MODULES = 'shell ends glazing details wheels cockpit engine running'.split()
PROJECT = ['build', 'forge', 'materials', 'studio', *MODULES, 'service', 'fitments', 'locations',
           'render', 'trimwork', 'inspect_model', 'surface_probe', 'pack_stills', 'measure_foredeck',
           'foredeck_motion', 'orbit_film', 'headlamp_doors', 'fixed_optics', 'front_studies', 'intake', 'carello', 'finishing_light', 'inserts', 'coachwork']


def type_to_geometry(stage=None):
    """Freeze the small text inserts, including meter faces, into portable reliefs."""
    stage = stage or forge.scene
    bpy.context.window.scene = stage
    layer = bpy.context.view_layer
    layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    to_delete = []
    for old in list(stage.objects):
        if old.type != 'FONT' or old.name in forge.original:
            continue
        data = bpy.data.meshes.new_from_object(old.evaluated_get(deps), depsgraph=deps)
        if not data or not len(data.vertices):
            if data:
                bpy.data.meshes.remove(data)
            continue
        name = old.name
        new = bpy.data.objects.new('Relief', data)
        new['Inscription'] = old.data.body
        for group in old.users_collection:
            group.objects.link(new)
        new.parent = old.parent
        new.matrix_parent_inverse = old.matrix_parent_inverse
        new.matrix_basis = old.matrix_basis
        to_delete.append((old, old.data, new, name))
    for old, font, new, name in to_delete:
        bpy.data.objects.remove(old, do_unlink=True)
        if font.users == 0:
            bpy.data.curves.remove(font)
        new.name = name
        new.data.name = name + ' / lettering'
    for face in forge.fonts.values():
        if not face.users:
            bpy.data.fonts.remove(face)
    forge.fonts.clear()
    print('Inscriptions converted to relief geometry', len(to_delete), flush=True)
    layer.update()


def configure(base):
    bpy.context.window.scene = base
    base.camera = bpy.data.objects['Poster']
    for face in list(bpy.data.fonts):
        if face.users == 0 and face.filepath.startswith('/System/Library/Fonts/'):
            bpy.data.fonts.remove(face)
    for sc in bpy.data.scenes:
        sc.use_fake_user = True
        sc.render.resolution_x = 2560
        sc.render.resolution_y = 1600
        sc.render.resolution_percentage = 100
        sc.render.filepath = '//../output/Views/' + sc.camera.name + '-render.png'
        sc.render.use_file_extension = True
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGB'
        sc.unit_settings.system = 'METRIC'
        sc.unit_settings.length_unit = 'MILLIMETERS'
        sc.unit_settings.scale_length = 1.0
        sc.cycles.samples = 80
        sc.cycles.device = 'CPU'   # portable on hosts without the Metal preference
        sc['Camera shelf'] = 'Select any camera in the Outliner and set it as active.'
        sc['Scale'] = '1 Blender unit = 1 metre. Design coordinates in mm.'
        sc['Version'] = 'F40 | Atelier / 1990 European road car'
        for ob in sc.objects:
            if ob.name.startswith(('Silk •', 'Infinity cove', 'Central pad')):
                ob.display_type = 'WIRE'
                ob.hide_select = True
    for ob in list(bpy.context.selected_objects):
        ob.select_set(False)
    bpy.context.view_layer.objects.active = None
    for group in bpy.data.collections:
        if group.name[:2] in ('90', '91') or 'light and location' in group.name:
            group.hide_select = False
    for screen in bpy.data.screens:
        for area in screen.areas:
            sp = area.spaces.active
            if area.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'
                sp.shading.light = 'STUDIO'
                try:
                    sp.shading.studio_light = 'paint.sl'
                except (TypeError, ValueError):
                    pass
                sp.shading.color_type = 'MATERIAL'
                sp.shading.show_cavity = False
                sp.shading.show_specular_highlight = True
                sp.clip_start = .003
                sp.clip_end = 400
                sp.overlay.show_overlays = False
                sp.show_gizmo = False
                region = sp.region_3d
                region.view_location = (.071, 0, .05)
                region.view_rotation = base.camera.rotation_euler.to_quaternion()
                region.view_distance = 6.25
                region.view_perspective = 'CAMERA' if screen.name == 'Layout' else 'PERSP'
                region.view_camera_zoom = 11
            elif area.type == 'TEXT_EDITOR' and 'build.py' in bpy.data.texts:
                sp.text = bpy.data.texts['build.py']
    for cur in bpy.data.materials:
        if cur.name in ('windscreen', 'lexan', 'lamp glass', 'lens edge', 'clear'):
            cur.diffuse_color = (.024, .034, .045, 1)
        if cur.name in ('ruby', 'tangerine'):
            cur.diffuse_color = (.29, .002, .003, 1) if cur.name == 'ruby' else (.65, .12, .005, 1)
    bpy.context.view_layer.update()


def main():
    start = time.time()
    base = forge.scene
    complete = os.getenv('COMPLETE', '1') != '0'
    output = os.getenv('SAVE', '../../assets/F40_Rebuild.blend' if complete else '')
    if output and (D / output).resolve() == Path(bpy.data.filepath).resolve():
        raise ValueError('Choose a new SAVE path to preserve the Skydive file.')
    forge.prepare()
    materials.make()
    for key in os.getenv('PARTS', ' '.join(MODULES)).split():
        __import__(key).make()
        print('Built', key, round(time.time() - start, 2), flush=True)
    studio.studio()
    bpy.context.view_layer.update()
    if complete:
        import locations, service
        type_to_geometry()
        import trimwork
        trimwork.install(base)
        workshop = service.make()
        workshop.camera = bpy.data.objects['Workshop']
        type_to_geometry(workshop)
        bpy.context.window.scene = base
        locations.make(base)
        studio.link_bounce(base)
        import finishing_light
        finishing_light.install(base)
        for filename in PROJECT:
            path = D / (filename + '.py')
            if path.exists():
                entry = bpy.data.texts.load(str(path), internal=True)
                entry.use_module = False
        guide = bpy.data.texts.new('00  /  F40  /  Read me')
        guide.write('F40    /    ROSSO CORSA\n\n'
                    'Animation workspace: play frames 1-360 for a moving camera. No script is needed.\n'
                    '01   Studio    Closed car. F12 renders the active camera.\n'
                    '02   Officina  Driver door open and rear clamshell raised.\n'
                    '03   Strada    Outdoor view in sunlight.\n'
                    '04   Sera      Evening light.\n\n'
                    'Use the Scene menu at top right to switch sets. The Viewport Overlays icon restores the grid and outlines.\n'
                    'Switch on overlays and select the assembly or the individual parts to edit.\n'
                    'The original geometry is kept in collection 99, hidden by default.\n'
                    'Nordschleife edition. The associated film uses a separately rigged car in its own scene.\n'
                    'Fixed lamps: OpticsPlan, OpticsHigh, OpticsLeft, OpticsRight.\n'
                    'Front openings: IntakeFace, IntakeRake, IntakeNear, IntakeProfile, IntakeSweep, IntakeSide, IntakePair.\n'
                    'Find vehicle measurements and reference comparisons in output/Checks/.\n'
                    'Nominal dimensions 4358 × 1970 × 1124 mm. Wheelbase 2450 mm.\n'
                    'The scenes are a photographic reconstruction with approximated hidden parts.')
        configure(base)
        import orbit_film
        orbit_film.install(base, workspace=True)
        if base.camera.name != 'Poster':
            raise RuntimeError('The closed car should open at the studio camera.')
    print('Built scene', len(bpy.data.objects), time.time() - start, flush=True)
    if output:
        if not (D / output).is_file():
            bpy.context.preferences.filepaths.save_version = 0
        (D / output).parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(D / output), compress=True, relative_remap=False)
    if os.getenv('VIEWS'):
        if complete:
            import render
            render.main()
        else:
            studio.render()


if __name__ == '__main__':
    main()
