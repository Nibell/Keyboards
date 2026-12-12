"""Render PNG previews of the 3D variants (GLB) with pyvista.  Usage: python render_3d.py <dir-with-glb>"""
import glob
import os
import sys

import pyvista as pv

D = sys.argv[1]
VIEWS = {  # name -> (camera position direction, up)
    'q1-exploded': ((-1.0, -1.6, 1.1), (0, 0, 1)),
}
for path in sorted(glob.glob(os.path.join(D, '*.glb'))):
    n = os.path.basename(path)[:-4]
    p = pv.Plotter(off_screen=True, window_size=(1800, 1100))
    p.import_gltf(path)
    p.set_background('white')
    p.enable_anti_aliasing('ssaa')
    # glTF is y-up; model was z-up -> after conversion the keyboard top faces +y
    p.camera_position = 'xy'
    p.camera.up = (0, 1, 0)
    p.camera.azimuth = 0
    p.camera.elevation = 0
    d = (0.15, 0.9, 1.0) if n != 'q1-exploded' else (0.6, 0.6, 1.0)
    p.camera.position = d
    p.camera.focal_point = (0, 0, 0)
    p.camera.up = (0, 1, 0)
    p.reset_camera()
    p.camera.zoom(1.35 if n != 'q1-exploded' else 1.15)
    out = os.path.join(D, n + '.png')
    p.screenshot(out)
    p.close()
    print('wrote', out)
