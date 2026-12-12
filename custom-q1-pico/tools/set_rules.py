import json, sys
p = sys.argv[1]
d = json.load(open(p))
r = d.setdefault('board', {}).setdefault('design_settings', {}).setdefault('rules', {})
r.update(min_copper_edge_clearance=0.3, min_clearance=0.2, min_track_width=0.2, min_via_diameter=0.6, min_through_hole_diameter=0.3)
json.dump(d, open(p, 'w'), indent=2)
