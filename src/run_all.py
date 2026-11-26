"""Build every printable file for one or more MemoMind One frame styles.

usage:  python src/run_all.py gotham=/path/ONE-OF2-Gotham.obj archive=/path/ONE-OY4-Archive.obj nomad=/path/ONE-OM6-Nomad.obj
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from mm_geometry import load_style, rear_face
import build_trace, build_clipin, build_nolens, check_fit
from render_preview import preview, trace_preview

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def run(name, obj, nolens=True):
    S = load_style(name, obj); S['obj'] = obj
    d = os.path.join(ROOT, 'frames', name); os.makedirs(d, exist_ok=True)
    summary = dict(style=name, source_obj=os.path.basename(obj), lip_depth_mm=round(rear_face(S), 2))
    b = S['OD']['front']['opening'].bounds; summary['cad_front_opening_mm'] = [round(b[2]-b[0], 2), round(b[3]-b[1], 2)]
    b = S['OD']['rear']['pocket'].bounds; summary['cad_rear_pocket_mm'] = [round(b[2]-b[0], 2), round(b[3]-b[1], 2)]
    for kind in ('outer', 'inner'):
        summary[kind] = build_trace.build(S, kind, f'{d}/{kind}')
        X = '_' + name.title()
        trace_preview(f'{d}/{kind}/{kind.upper()}_trace_frame{X}.stl', f'{d}/{kind}/{kind.upper()}_preview{X}.png', f'{name.title()} {kind.upper()} trace frame')
    # wrapped clip-in: only used for the 3D collision check (the flat print is what gets made)
    info, fw = build_clipin.build(S, 'slim', '/tmp/clipin_check')
    summary['clipin_fit_check'] = check_fit.check(S, fw)
    for preset in ('slim',):
        info, _ = build_clipin.build(S, preset, f'{d}/clipin_flat', flat=True, wire_side=build_clipin.WIRE_SIDE.get(name, 'lens'))
        summary['clipin_flat_' + preset] = info
    import make_order_sheet
    make_order_sheet.make_all(S, os.path.join(ROOT, 'frames'))
    if nolens:
        os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
        build_nolens.build(S, os.path.join(ROOT, 'dist', f'{name}_frame_no_lenses.zip'))
    json.dump(summary, open(f'{d}/summary.json', 'w'), indent=1, default=float)
    return summary

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        name, obj = arg.split('=', 1)
        s = run(name, obj)
        print(name, 'clip-in check:', s['clipin_fit_check'])
