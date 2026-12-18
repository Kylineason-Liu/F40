"""5 mm sampling of both actual hood meshes. Run through Blender -b -Y.
Keeps triangles, material, lighting and the two .blend files unmodified.
The JSON records the longitudinal and transverse sections separately.
"""
import os
import sys
from pathlib import Path
import json
import bpy
import numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from surface_probe import panel_tree


def turns(z):
    slope = np.rad2deg(np.arctan2(z[:, 2:] - z[:, :-2], 10.))
    bend = np.abs(slope[:, 2:] - slope[:, :-2])
    bad = ~np.isfinite(np.lib.stride_tricks.sliding_window_view(z, 5, axis=1)).all(axis=-1)
    bend[bad] = np.nan
    return np.pad(bend, ((0, 0), (2, 2)), constant_values=np.nan)


def metric(field, x, y, region=None):
    valid = np.isfinite(field)
    if region is not None:
        valid &= region
    vals = field[valid]
    idx = np.unravel_index(np.argmax(np.where(valid, field, -1.)), field.shape)
    iy, ix = idx
    return {
        'count': int(len(vals)),
        'mean_deg': round(float(vals.mean()), 5),
        'p50_deg': round(float(np.percentile(vals, 50)), 5),
        'p95_deg': round(float(np.percentile(vals, 95)), 5),
        'p99_deg': round(float(np.percentile(vals, 99)), 5),
        'peak_deg': round(float(vals.max()), 5),
        'peak_location_mm': [int(x[ix]), int(y[iy])],
        'over_2deg': int((vals > 2).sum()),
        'over_5deg': int((vals > 5).sum())
    }


def scan():
    tree = panel_tree()
    x, y = np.arange(35, 1401, 5), np.arange(-895, 896, 5)
    z = np.empty((len(y), len(x)))
    for j, ordinate in enumerate(y):
        for i, station in enumerate(x):
            pt = tree.ray_cast((station, ordinate, 1500.), (0, 0, -1), 1400.)[0]
            z[j, i] = pt.z if pt is not None else np.nan
    longitudinal = turns(z)
    transverse = turns(z.T).T
    xx, yy = np.meshgrid(x, y)
    regions = {
        'all': None,
        'central_plate': (np.abs(yy) <= 460),
        'ridge_zone': (np.abs(yy) > 460) & (np.abs(yy) < 555),
        'fenders': (np.abs(yy) >= 555)
    }
    data = {
        'source': Path(bpy.data.filepath).name,
        'coordinates': 'Design mm. Station x aft of the splitter, lateral y positive left. Grid 5 mm. '
                       'Only the two composite panels up to 1,400 mm are used. Adjacent 10 mm chords '
                       'must have 5 valid consecutive samples. Separate inserts are excluded.',
        'interpretation': 'This measures changes in surface direction. The transverse data include '
                          'the intentional creases alongside the central section of the hood.',
        'rows': int(len(y)), 'columns': int(len(x)), 'ray_count': int(z.size),
        'panel_hits': int(np.isfinite(z).sum()),
        'longitudinal': {key: metric(longitudinal, x, y, mask) for key, mask in regions.items()},
        'transverse': {key: metric(transverse, x, y, mask) for key, mask in regions.items()}
    }
    path = root / os.getenv('DENSE_REPORT', 'Checks/foredeck_grid.json')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + '\n')
    if os.getenv('DENSE_ARRAYS'):
        np.savez_compressed(root / os.environ['DENSE_ARRAYS'], x=x, y=y, z=z, longitudinal=longitudinal,
                            transverse=transverse)
    print('Evaluated', data['source'], data['panel_hits'], 'hits')
    for d in ['longitudinal', 'transverse']:
        print(d, data[d]['all'])


if __name__ == '__main__':
    scan()
