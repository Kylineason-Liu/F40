"""Check the actual front panel triangles of the active .blend in design millimetres.
Sample both sides, ignoring through-holes. Run using Blender's Python.
The optional PROFILE variable points to a JSON file with a previous set of curves.
"""
import os
import sys
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
dst = root / os.environ.get('PROBE_REPORT', 'Checks/surface_mesh.json')


def sample_lines():
    if os.getenv('PROFILE'):
        return json.loads((root / os.environ['PROFILE']).read_text())
    from shell import top, edgeY
    lines = []
    for y in [0, 127, 275, 400, 447, 540, 590, 645, 702, 750, 786, 817, 845, 870]:
        xyz = [top(i, y) for i in range(1461) if y <= edgeY(i)]
        px, _, pz = np.asarray(xyz).T
        px0 = max(42, 10 * np.ceil((px.min() + 3) / 10))
        x = np.arange(px0, 1097 if y < 472 else 1397, 5)
        lines.append(dict(x=x, y=y, z=np.interp(x, px, pz)))
    return lines


def panel_tree():
    deps = bpy.context.evaluated_depsgraph_get()
    verts = []
    faces = []
    count = 0
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith('Bonnet • composite shell') or obj.hide_render:
            continue
        ev = obj.evaluated_get(deps)
        m = ev.to_mesh()
        coords = np.empty((len(m.vertices), 3), np.float32)
        m.vertices.foreach_get('co', coords.ravel())
        t = np.array(ev.matrix_world)
        coords = (coords @ t[:3, :3].T + t[:3, 3]) * [-1000, 1000, 1000] + [2273, 0, 470]
        m.calc_loop_triangles()
        indices = np.empty((len(m.loop_triangles), 3), np.int32)
        m.loop_triangles.foreach_get('vertices', indices.ravel())
        faces.extend((indices + len(verts)).tolist())
        verts.extend(coords.tolist())
        ev.to_mesh_clear()
        count += 1
    if count != 2:
        raise RuntimeError('In the closed car scene, expected both composite shell panels.')
    return BVHTree.FromPolygons(verts, faces, all_triangles=True)


def summary(values):
    a = np.abs(np.array(values, dtype=float))
    return dict(count=len(a), peak=round(float(a.max()), 4), p95=round(float(np.percentile(a, 95)), 4),
                mean=round(float(a.mean()), 4))


def main():
    tree = panel_tree()
    measures = []
    errors = []
    bends = []
    matching = []
    for section in sample_lines():
        x = np.asarray(section['x'])
        y = section['y']
        heights = []
        for offset in ((y, -y) if y else (0,)):
            row = []
            for xx in x:
                p, normal, ix, depth = tree.ray_cast((xx, offset, 1500.), (0, 0, -1), 1400.)
                row.append(float(p.z) if p is not None else np.nan)
            z = np.asarray(row)
            heights.append(z)
            delta = (z - np.asarray(section['z']))
            delta = delta[np.isfinite(delta)]
            errors.extend(delta.tolist())
            angles = np.degrees(np.arctan((z[2:] - z[:-2]) / 10))
            change = np.abs(angles[2:] - angles[:-2])
            valid = np.isfinite(np.lib.stride_tricks.sliding_window_view(z, 5)).all(axis=1)
            change[~valid] = np.nan
            peak_x = x[2:-2][np.nanargmax(change)]
            change = change[valid]
            bends.extend(change.tolist())
            measures.append(dict(y_mm=offset, hit_height_error_mm=summary(delta),
                                 turn_deg=summary(change), peak_station_mm=int(peak_x)))
        if len(heights) == 2:
            diff = heights[0] - heights[1]
            matching.extend(diff[np.isfinite(diff)].tolist())
    result = dict(file=Path(bpy.data.filepath).name, method=(
        'Orthogonal ray casts on the two evaluated composite panels. At each 5 mm sample, '
        'compare the hit to the untrimmed design height. Adjacent 10 mm chords are scored only '
        'if all five sample locations hit the same panel. Excludes separate covers, edges and ducts. '
        'Positive Y is on the driver side. No comparison to real-world dimensions is implied.'),
        samples=measures, hit_height_error_mm=summary(errors), turn_deg=summary(bends),
        mirror_difference_mm=summary(matching))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    for name in ('hit_height_error_mm', 'turn_deg', 'mirror_difference_mm'):
        print(name, result[name])
    print('Largest turns', sorted([(r['turn_deg']['peak'], r['y_mm'], r['peak_station_mm'])
                                   for r in measures], reverse=True)[:6])


if __name__ == '__main__':
    main()
