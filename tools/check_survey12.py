"""Read back the finished v13 GXP: original blocks, indexed mesh, UVs and walk grid.

This check doesn't use the generator's in-memory meshes or its list of edges.
Run against a release or an extracted copy, with the matching survey12.json.
"""
from pathlib import Path
from collections import deque
import argparse
import json
import struct
import numpy as np
from prepare_scene import blocks, xpress, parse, duplicates, sha, file_sha, require
from check_surfaces import audit as surface_audit

HERE = Path(__file__).resolve().parent
BASE = 'a2c255e0a2227e4c2cac031adb9d909a0b858e37c262941331014be06815213d'
BASE_MESH = 'ddd5f9d7c20858c9c7e29e96d65e87347219af21ea9c228e22b627f516b3d7e5'
CHANGED = {'campus.mesh', 'footways.bin'}


def read_grid(data):
    magic, count = struct.unpack_from('<4sI', data)
    w, h = 563, 529
    require(magic == b'GXW8' and 0 < count <= w*h*9 and len(data) == 8+count*32,
            'invalid navigation header')
    points = np.ndarray((count, 3), '<f4', data, 8, strides=(32, 4))
    links = np.ndarray((count, 4), '<i4', data, 20, strides=(32, 4))
    margin = np.ndarray((count,), '<i4', data, 36, strides=(32,))
    require(np.isfinite(points).all() and (points[:, 1] >= -4.396).all()
            and (points[:, 1] <= 22.121).all(), 'bad ground elevation')
    xz = points[:, (0, 2)].astype(np.float64) + (91.52, 86)
    lattice = np.rint(xz/.32).astype(np.int32)
    require(np.max(np.abs(xz-lattice*.32)) < .00003
            and ((lattice >= 0) & (lattice < (w, h))).all(), 'off grid')
    cell = lattice[:, 0] + w*lattice[:, 1]
    require((np.diff(cell) >= 0).all(), 'unordered cells')
    same = cell[1:] == cell[:-1]
    require((np.diff(points[:, 1])[same] < -.025).all(), 'duplicated or unordered levels')
    require(((links >= -1) & (links < count)).all(), 'bad walk index')
    require(((margin >= 0) & (margin <= 32)).all() and
            np.array_equal(margin == 0, np.any(links == -1, axis=1)), 'bad edge margin')
    worst = 0.
    for side, delta in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        a = np.flatnonzero(links[:, side] != -1)
        b = links[a, side]
        require(np.array_equal(links[b, (side+2) % 4], a), 'asymmetric walk edge')
        require((lattice[b]-lattice[a] == delta).all(), 'skipped cell')
        require((np.abs(margin[b]-margin[a]) <= 1).all(), 'discontinuous edge margin')
        worst = max(worst, float(np.max(np.abs(points[b, 1]-points[a, 1]), initial=0)))
    require(worst <= .37601, 'excessive step height')
    # Enumerate the actual component; a collection of isolated, locally valid
    # islands must not pass simply because every stop has a nearby vertex.
    seen = bytearray(count)
    seen[0] = 1
    todo = deque([0])
    while todo:
        for k in links[todo.popleft()]:
            if k >= 0 and not seen[k]:
                seen[k] = 1
                todo.append(k)
    require(all(seen), 'disconnected grid')
    return dict(nodes=count, bidirectional_links=int(np.count_nonzero(links >= 0))//2,
                components=1, max_link_rise_m=round(worst, 6))


def inspect(scene, report):
    info = json.loads(report.read_text('utf8'))
    original = json.loads((HERE/'photos12/v111-blocks.json').read_text('utf8'))
    require(info['base_package'] == BASE and info['base_mesh'] == BASE_MESH
            and info['verified_navigation'] and info['sha256'] == file_sha(scene),
            'wrong source or report, quick draft or stale package')
    require(len(original) == info['blocks'] == 48 and info['unchanged'] == 46
            and set(info['updated']) == CHANGED, 'unexpected change list')
    require(info['stages'] == ['bohui', 'atrium', 'basement', 'sport', 'entry', 'academy', 'perimeter']
            and info['bohui']['steps'] == 32 and info['atrium']['wells_in_steps'] == 5
            and info['raincourt']['table_count'] == 10 and len(info['bozhi']['doors']) == 3
            and info['classroom']['seats_per_room'] == 42 and info['classroom']['copies'] == 7
            and info['south_stair']['risers'] == [8]*4
            and set(info['track_portals']) >= {'D', 'B', 'central_exit'}
            and info['small_garden']['clear_to_jamb_m'] > 1.2 and info['pool_stair']
            and info['blue_portal'] and info['teaching_hall'], 'incomplete placement pass')
    require(info['west_access']['lightwell_preserved']
            and info['west_access']['side_door_destination'] is None
            and info['outer_walk']['old_dashes_removed'] == 48
            and info['outer_walk']['not_a_property_line']
            and info['north_flight']['rises_fitted'] == [16,16]
            and len(info['north_niche']['west_facing_door_centres']) == 2
            and len(info['side_alley']['model_path']) >= 8, 'west or north link missing')
    require(info['cross_street']['level_2_retained']
            and info['hall1_fit']['rigid_accessory_vertices'] > 120000
            and info['hall1_fit']['rigid_primitive_splits'] == 0
            and info['hall1_fit']['upper_ring_transform'] == 'identity'
            and len(info['canopy_columns']['round']) == 3
            and len(info['canopy_columns']['inclined']) == 5
            and len(info['cross_canopy']['square_post_centres']) == 10
            and len(info['daylight_opening']['recessed_edge']) >= 8
            and len(info['film_turn']['path']) == 16
            and info['film_turn']['min_axis_to_grass_m'] > .8, 'street / canopy layout mismatch')
    require(info['east_plaza']['retired_high_trees'] == 7
            and len(info['east_exhibits']['display_centres_xz']) == 6
            and info['south_entry_corridor']['clear_below_fittings'] > 3
            and info['garden_reconciliation']['paired_leaf_lods'], 'east and south placements missing')
    fence = info['b_fence']
    require(fence['new_panels'] == len(fence['field_xz'])-1 == 9
            and fence['original_panels'] == 7 and fence['shift_x_m'] == 2.784
            and fence['relaid_apron_m2'] > 69
            and abs(fence['tangent_on_bridge'][1]-20.752) < .001, 'bad B link return')
    seen = set()
    results = dict(sha256=info['sha256'], unchanged_blocks=0, raw_sha256={})
    for key, blob, size in blocks(scene):
        require(key in original, 'unexpected key: '+key)
        seen.add(key)
        pair = [sha(blob), size]
        if key not in CHANGED:
            require(pair == original[key], 'modified original block: '+key)
            results['unchanged_blocks'] += 1
            continue
        require(pair != original[key], 'unmodified target: '+key)
        raw = xpress(blob, size) if size else blob
        digest = sha(raw)
        require(digest == info['updated'][key], 'payload hash mismatch: '+key)
        results['raw_sha256'][key] = digest
        if key == 'campus.mesh':
            require(digest == info['mesh_sha256'], 'stale mesh report')
            mesh = parse(raw)
            require(len(mesh) == info['groups'] and all(len(b.t) for b in mesh)
                    and sum(len(b.t) for b in mesh) == info['triangles'], 'bad mesh counts')
            check = duplicates(mesh, False)
            require(check['coincident'] == 0, 'coincident faces >1 cm2 remain')
            results['geometry'] = dict(groups=len(mesh), triangles=info['triangles'],
                                       duplicates_over_1cm2=check['coincident'])
            del mesh
        else:
            results['navigation'] = read_grid(raw)
            require(results['navigation']['nodes'] == info['nodes'], 'stale navigation')
        del raw
    require(seen == set(original) and results['unchanged_blocks'] == 46, 'missing block')
    uv = surface_audit(scene)
    require(uv['inactive_charts'] == 0 and uv['plaster_faces'] == 3552
            and uv['checked_triangles'] > 2000000, 'collapsed or incomplete surfaces')
    results['surfaces'] = uv
    return results


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene', type=Path)
    p.add_argument('--report', type=Path, default=HERE.parent/'build/survey12.json')
    p.add_argument('--out', type=Path)
    args = p.parse_args()
    checked = inspect(args.scene, args.report)
    data = json.dumps(checked, ensure_ascii=False, indent=2)+'\n'
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(data, 'utf8')
    print(data, end='')
    print('PASS released mesh, materials, navigation and original resource identities')
