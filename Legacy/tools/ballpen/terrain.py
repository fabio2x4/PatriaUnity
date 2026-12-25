"""Terrain in ballpoint: for each walk line, a ground piece, its top face split along his line, and the grass lip over his feet.

Writes the drawings into art/ballpen, their entries into art/ballpen.json, and a summary with the level entries to paste.
Same conventions as tools/inland/inland.py, so a piece drops in where a pressed one was: the drawn top is 20 under the line
he walks, the tread runs 22 above it to 20 below, and the ground reaches world y 790 so no strip shows under it.
Run: py tools/ballpen/terrain.py <pieces.json> <summary.json>
     pieces.json: {"X": world x of the first piece, "N": first BP number, "Width": 1600,
                   "TreadFar": 22, "TreadNear": 20 (the face behind and in front of his line), "TreadOp": {"Patch", "Ruts", "Clods"},
                   "Pieces": [{"Stem": "K", "Word": "EARTH", "Note": "...", "Line": [[x in piece, world y], ...],
                               "Paper": "papel" or another ink to print the earth on, "EarthStops": [[x, [[ink, weight], ...]], ...] to turn
                               it into others across the piece (so neighbours meet in one colour), "Ground": {extra ground op fields}, "Grass": true,
                               "Tread": {"Paper", "PaperTo", "PaperAcross" or "PaperStops" for the top face, papel if absent},
                               "TreadDepth": [[x in piece, far, near], ...] to vary the tread's width along the piece,
                               "TreadExtra": [ops in world x, y] laid on the top face}],
                   "Verge": {"Land": colour of the backdrop's land, "Blend": its share at the far edge, "Tufts", "TuftHeight"} (verge.py lays the rest)}
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relief

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
ART = os.path.join(ROOT, 'art')


def at(line, x):
    if x <= line[0][0]:
        return line[0][1]
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return line[-1][1]


def shifted(op, dx, dy):
    """An op moved by dx, dy: every point list and single point in it."""
    out = {}
    for k, v in op.items():
        if k in ('Points', 'Spine', 'Region', 'Path', 'Along', 'Edge', 'Line'):
            out[k] = [[round(x + dx, 1), round(y + dy, 1)] for x, y in v]
        elif k in ('At', 'Start'):
            out[k] = [round(v[0] + dx, 1), round(v[1] + dy, 1)]
        else:
            out[k] = v
    return out


def write(name, doc):
    with open(os.path.join(ART, 'ballpen', name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=1)
        f.write('\n')


KEEP = ('Bleed', 'Pad', 'Inset', 'Ruled')
#--- Room over a verged tread's far edge for the tussocks standing on it.
VERGE_ROOM = 22


def upsert(entries):
    path = os.path.join(ART, 'ballpen.json')
    book = json.load(open(path, encoding='utf-8'))
    #--- An entry already there is replaced where it stands, so the book's order does not depend on which level was built last.
    new = {e['Name']: e for e in entries}
    #--- Kept from the book when a rebuilt entry does not name its own: Bleed and the Pad or Inset build.py grew (the same KEEP as palmar.py).
    new.update({e['Name']: dict({k: e[k] for k in KEEP if k in e}, **new[e['Name']]) for e in book['Drawings'] if e['Name'] in new})
    have = {e['Name'] for e in book['Drawings']}
    book['Drawings'] = [new.get(e['Name'], e) for e in book['Drawings']] + [e for e in entries if e['Name'] not in have]
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(book, f, indent=2)
        f.write('\n')


def build(plan, bottom=790):
    x0, n, W = plan['X'], plan['N'], plan.get('Width', 1600)
    #--- How far the tread's face runs behind his line and in front of it; a deeper face reads as seen more from above. TreadOp adds tread fields.
    far_d, near_d, top_op = plan.get('TreadFar', 22), plan.get('TreadNear', 20), plan.get('TreadOp', {})
    #--- Relief: the plane drawn with an irregular shape and things across it (tools/ballpen/relief.py); its line never moves.
    rel = relief.Relief(plan['Relief']) if 'Relief' in plan else None
    #--- A plain plan's edges still play (never a belt): "Edges" {"Seed", "Far", "Near", "Lobe", "Jag", "Calm"}, calmed to nothing at the plan's
    #--- ends, where another plan's own edges take over.
    end = x0 + W * len(plan['Pieces'])
    spec = dict({'Seed': 1895 + n, 'Far': 20, 'Near': 22, 'Lobe': 30, 'Earthworks': False}, **plan.get('Edges', {}))
    spec['Calm'] = [{'From': x0 - 9999, 'To': x0, 'Edges': 0}, {'From': end, 'To': end + 9999, 'Edges': 0}] + spec.get('Calm', [])
    play = relief.Relief(spec)
    jag_a = spec.get('Jag', 8.0)
    #--- "Verge" {"Land", "Blend", "Tufts"}: the land behind the far edge (tools/ballpen/verge.py) is laid at the level; here the tread's far edge
    #--- takes a share of that land's colour and tussocks along it, so the two planes meet as one country, not a cliff (Fabio, 2026-12-23).
    verge = plan.get('Verge')
    #--- The whole walk line in world x, so a step drawn as earth (relief.earthworks) is drawn the same by the pieces either side of a seam.
    world = [(x0 + k * W + x, y) for k, p in enumerate(plan['Pieces']) for x, y in p['Line']]
    world = [q for i, q in enumerate(world) if i == 0 or q[0] > world[i - 1][0]]
    entries, summary = [], []
    for p in plan['Pieces']:
        if rel:
            summary.append(build_relief(plan, p, rel, x0, n, W, far_d, near_d, top_op, bottom, entries, world))
            x0 += W
            n += 3
            continue
        stem, word, line = p['Stem'], p['Word'], [tuple(v) for v in p['Line']]
        g, t, l = f'BP{n:03d}{word}{stem}', f'BP{n + 1:03d}TREAD{stem}', f'BP{n + 2:03d}LIP{stem}'
        ys = [y for _, y in line]
        #--- The tread's far and near depth at each x of the line: the plan's, or one depth all along.
        depth = p.get('TreadDepth')
        fd = [round(float(np.interp(x, [d[0] for d in depth], [d[1] for d in depth])), 1) if depth else far_d for x, _ in line]
        nd = [round(float(np.interp(x, [d[0] for d in depth], [d[2] for d in depth])), 1) if depth else near_d for x, _ in line]
        gy, ty = int(np.floor(min(ys))) - 12, min(y - f for (_, y), f in zip(line, fd)) - 8
        ty = int(np.floor(ty)) if depth else ty
        #--- A piece may stop short of the world's bottom where no view of it reaches that far down (L4's heights): its own Bottom.
        gh, th = p.get('Bottom', bottom) - gy, max(y + n for (_, y), n in zip(line, nd)) - ty + 26
        top = [[x, round(y - gy + n, 1)] for (x, y), n in zip(line, nd)]
        #--- Extra ops are drawn over the earth, in world pixels less the piece's corner (x0, gy - near_d): a rock face's bedding and stones.
        extra = [shifted(o, -x0, near_d - gy) for o in p.get('Extra', [])]
        #--- ToneLine [[x in piece, world y], ...]: the smoother line the earth's depth is measured from, so it runs on under a step.
        tone = {'ToneLine': [[x, round(y - gy + near_d, 1)] for x, y in p['ToneLine']]} if 'ToneLine' in p else {}
        write(g, dict({'Note': p.get('Note', ''), 'Size': [W, gh], 'Seed': 1895 + n, 'Paper': p.get('Paper', 'papel'), 'Joins': 'x'},
                      **{k: p[k] for k in ('PaperTo', 'PaperAcross') if k in p}, **({'PaperStops': p['EarthStops']} if 'EarthStops' in p else {}),
                      Ops=[dict({'Op': 'ground', 'Line': top}, **p.get('Ground', {}), **tone)] + extra))
        tl = [[x, y - ty] for x, y in line]
        #--- The face's edges straight over and under his line: a slope's far edge would go up and to the left in the front's projection,
        #--- but past about 25 degrees (1 / oblique.RUN) that face turns away from the view, so a slope keeps this one.
        far_edge = [[x, y - f] for (x, y), f in zip(tl, fd)]
        near_edge = [[x, y + n] for (x, y), n in zip(tl, nd)]
        #--- Never a belt (Fabio 2026-12-14): the edges get relief.edges' play by world x, unless the piece or plan says "Ruled".
        lines = {}
        if not (p.get('Ruled') or plan.get('Ruled')):
            e = relief.edges(play, x0, W, line, fd, nd)
            #--- Only out from the old edges, never in, whole play kept: lifted by its floor (far() dips 4 at most, near() 0.55 of Near),
            #--- so what stands there keeps its feet in the face it had.
            calm = lambda x: float(play._calm(np.array([x0 + x]), 'Edges')[0])
            #--- And crumbled at a short period (Jag), so no stretch of it runs even however calm the long swells are there.
            jag = lambda x, k: jag_a * calm(x) * (1.0 + 0.6 * float(relief.noise(x0 + x, 37, play.seed + k)) + 0.4 * float(relief.noise(x0 + x, 13, play.seed + k + 1)))
            e['far'] = [[x, round(y - 4.0 * calm(x) - 1.5 * jag(x, 40), 1)] for x, y in e['far']]
            e['near'] = [[x, round(y + 0.55 * play.near_a * calm(x) + jag(x, 50), 1)] for x, y in e['near']]
            ty = int(np.floor(min(y for _, y in e['far']))) - (8 + VERGE_ROOM if verge else 8)
            th = int(np.ceil(max(y for _, y in e['near']))) - ty + 26
            far_edge, near_edge = relief.shifted(e['far'], -ty), relief.shifted(e['near'], -ty)
            lines = dict(FarLine=0.55, NearLine=0.6)
            #--- The earth's drawn top (its heavy line) under the rim as it comes and goes, its depth measured from the smooth one.
            write(g, dict({'Note': p.get('Note', ''), 'Size': [W, gh], 'Seed': 1895 + n, 'Paper': p.get('Paper', 'papel'), 'Joins': 'x'},
                          **{k: p[k] for k in ('PaperTo', 'PaperAcross') if k in p}, **({'PaperStops': p['EarthStops']} if 'EarthStops' in p else {}),
                          Ops=[dict({'Op': 'ground', 'Line': [[x, min(y, gh - 40)] for x, y in relief.shifted(e['near'], -gy)]}, **p.get('Ground', {}),
                                    **(tone or {'ToneLine': top}))] + extra))
        #--- TreadExtra: ops laid on the top face after it, in world x and y: what is set in the ground or lies on it, a paving, a drain.
        on_top = [shifted(o, -x0, -ty) for o in p.get('TreadExtra', [])]
        rise = {}
        if verge and lines:
            walk = [[x, round(y - ty, 1)] for x, y in line]
            rise = {'PaperRise': {'Top': far_edge, 'Bottom': walk, 'Stops': [[0, {'Mix': ['paper', verge['Land']], 'By': verge.get('Blend', 0.3)}], [0.7, 'paper']]}}
            on_top = [{'Op': 'grasses', 'Far': far_edge, 'Near': near_edge, 'Line': walk, 'Count': 0, 'Height': verge.get('TuftHeight', 18),
                       'Edge': verge.get('Tufts', 1.0)}] + on_top
        write(t, dict({'Note': f'The top face over {g}, seen a little from above.', 'Size': [W + 10, th], 'Seed': 1896 + n, 'Joins': 'x'}, **p.get('Tread', {}), **rise,
                      Ops=[dict({'Op': 'tread', 'Far': far_edge, 'Near': near_edge}, **{**lines, **top_op, **p.get('TreadOp', {})})] + on_top))
        lip = [[x, y + 6] for x, y in near_edge]
        ops = [{'Op': 'grass', 'Line': lip, 'X0': 0, 'X1': W}] if p.get('Grass', True) else []
        #--- GrassRuns [[x0, x1], ...] in piece x: grass only along those, so none grows up a rock face.
        if 'GrassRuns' in p and ops:
            ops = [{'Op': 'grass', 'Line': lip, 'X0': a, 'X1': b} for a, b in p['GrassRuns']]
        write(l, {'Note': f'Grass along {t}\'s near edge, over his feet.', 'Size': [W + 10, th], 'Seed': 1897 + n, 'Ops': ops})
        cut = [[x, round(y - ty)] for x, y in line] + [[W + 10, round(line[-1][1] - ty)]]
        entries += [
            {'Name': g, 'Note': p.get('Note', '')},
            {'Name': t + 'FAR', 'Note': f'Far half of {t}, above the line he walks: a Tread.', 'From': t, 'Line': cut, 'Keep': 'above'},
            {'Name': t + 'NEAR', 'Note': 'Near half of the same face, below his line: passable, in front of what sinks.', 'From': t, 'Line': cut, 'Keep': 'below'},
            {'Name': l, 'Note': f'Grass along {t}\'s near edge, on its canvas.'},
        ]
        surface = [[2, gh - 2]] + [[min(max(x, 2), W - 2), round(y - gy)] for x, y in line] + [[W - 2, gh - 2]]
        level = [
            {'kind': 'sloped', 'Id': p.get('Id', f'ground {stem}'), 'Position': [x0, gy], 'Surfaces': [{'Vertices': surface}], 'TextureName': g, 'Scale': 1, 'Intent': 'Sloped'},
            {'kind': 'still', 'Id': p.get('Id', f'ground {stem}') + ' tread', 'Position': [x0, ty], 'TextureName': t + 'FAR', 'FrontTexture': l, 'Scale': 1, 'Intent': 'Still', 'Tread': True},
            {'kind': 'still', 'Id': p.get('Id', f'ground {stem}') + ' tread near', 'Position': [x0, ty], 'TextureName': t + 'NEAR', 'Scale': 1, 'Intent': 'Still', 'Passable': True},
        ]
        summary.append({'stem': stem, 'x': x0, 'gy': gy, 'ty': ty, 'ground': g, 'tread': t, 'lip': l, 'line': [[x0 + x, y] for x, y in line], 'level': level})
        print(g, t + 'FAR/NEAR', l, 'x', x0, 'gy', gy, 'ty', ty)
        x0 += W
        n += 3
    upsert(entries)
    return summary


def build_relief(plan, p, rel, x0, n, W, far_d, near_d, top_op, bottom, entries, world=None):
    """One piece of a plane in relief (relief.py): the earth under a rim that comes and goes, its face; the top face with a ragged far
    edge, and stacked on it the trodden path, the puddles, the tufts and stones; the grass over the rim. Same cards and level entries
    as build's, the tread's halves carrying the stack."""
    spec = plan['Relief']
    stem, word, line = p['Stem'], p['Word'], [tuple(v) for v in p['Line']]
    g, t, l = f'BP{n:03d}{word}{stem}', f'BP{n + 1:03d}TREAD{stem}', f'BP{n + 2:03d}LIP{stem}'
    depth = p.get('TreadDepth')
    fd = [float(np.interp(x, [d[0] for d in depth], [d[1] for d in depth])) if depth else far_d for x, _ in line]
    nd = [float(np.interp(x, [d[0] for d in depth], [d[2] for d in depth])) if depth else near_d for x, _ in line]
    e = relief.edges(rel, x0, W, line, fd, nd, world)
    ys = [y for _, y in line]
    gy = int(np.floor(min(ys))) - 12
    ty = int(np.floor(min(y for _, y in e['far']))) - relief.TOP_ROOM
    gh = p.get('Bottom', bottom) - gy
    th = int(np.ceil(max(y for _, y in e['near']))) - ty + relief.FOOT_ROOM
    sh = relief.shifted
    extra = [shifted(o, -x0, near_d - gy) for o in p.get('Extra', [])]
    write(g, dict({'Note': p.get('Note', ''), 'Size': [W, gh], 'Seed': 1895 + n, 'Paper': p.get('Paper', 'papel'), 'Joins': 'x'},
                  **{k: p[k] for k in ('PaperTo', 'PaperAcross') if k in p}, **({'PaperStops': p['EarthStops']} if 'EarthStops' in p else {}),
                  Ops=[dict({'Op': 'ground', 'Line': sh(e['near'], -gy), 'ToneLine': sh(e['smooth'], -gy)}, **p.get('Ground', {})),
                       {'Op': 'bank', 'Line': sh(e['near'], -gy), 'Roots': spec.get('Roots', 6), 'Stones': spec.get('BankStones', 3)}] + extra))
    far, near, walk = sh(e['far'], -ty), sh(e['near'], -ty), sh(e['line'], -ty)
    back, front = sh(e['back'], -ty), sh(e['front'], -ty)
    on_top = [shifted(o, -x0, -ty) for o in p.get('TreadExtra', [])]
    write(t, dict({'Note': f'The top face over {g}, seen a little from above, its edges in relief.', 'Size': [W + 10, th], 'Seed': 1896 + n, 'Joins': 'x'},
                  **p.get('Tread', {}), Ops=[dict({'Op': 'tread', 'Far': far, 'Near': near, 'FarLine': 0.55}, **({'Faces': e['faces']} if e['faces'] else {}),
                                **{**top_op, **p.get('TreadOp', {})})] + on_top))
    stack = [t + '_1', t + '_2', t + '_3', t + '_4']
    size = {'Size': [W + 10, th]}
    mud = p.get('Path', {'Paper': 'brown'})
    write(stack[0], dict({'Note': f'Card 1 of {t}: the mud the column has churned up.', **size, 'Seed': 1898 + n}, **mud,
                         Ops=[{'Op': 'patches', 'Far': far, 'Near': near, 'Back': back, 'Front': front, 'Prints': spec.get('Prints', 40)}]))
    write(stack[1], {'Note': f'Card 2 of {t}: the rain standing in puddles.', **size, 'Seed': 1899 + n, 'Paper': spec.get('PuddlePaper', 'tealfar'),
                     'Ops': [{'Op': 'puddles', 'Far': far, 'Near': near, 'Back': back, 'Front': front, 'Count': spec.get('Puddles', 2.0), 'Faces': e['faces']}]})
    write(stack[2], {'Note': f'Card 3 of {t}: stones lying on the face.', **size, 'Seed': 1900 + n, 'Paper': spec.get('StonePaper', 'coral'),
                     'Ops': [{'Op': 'stones', 'Far': far, 'Near': near, 'Count': spec.get('Stones', 3)}]})
    bare = not p.get('Grass', True)
    write(stack[3], {'Note': f'Card 4 of {t}: the grass standing in tussocks across the face and along its far edge.', **size, 'Seed': 1901 + n,
                     'Paper': spec.get('GrassPaper', 'leaf'),
                     'Ops': [{'Op': 'grasses', 'Far': far, 'Near': near, 'Line': walk, 'Count': spec.get('Tufts', 24) * (0.25 if bare else 1),
                              'Height': spec.get('TuftHeight', 28), 'Edge': 0.35 if bare else 1.0}]})
    ops = [{'Op': 'grass', 'Line': sh(near, 6), 'X0': 0, 'X1': W}, {'Op': 'hang', 'Line': sh(near, 1), 'X0': 0, 'X1': W},
           {'Op': 'grasses', 'Far': far, 'Near': near, 'Line': walk, 'Height': spec.get('RimHeight', 34), 'Rim': True}] if not bare else \
          [{'Op': 'hang', 'Line': sh(near, 1), 'X0': 0, 'X1': W, 'Spacing': [40, 140]}]
    write(l, {'Note': f'Grass along {t}\'s near edge, over his feet and hanging over the rim.', **size, 'Seed': 1897 + n, 'Paper': spec.get('GrassPaper', 'leaf'), 'Ops': ops})
    cut = [[x, round(y - ty)] for x, y in line] + [[W + 10, round(line[-1][1] - ty)]]
    entries += [
        {'Name': g, 'Note': p.get('Note', '')},
        {'Name': t + 'FAR', 'Note': f'Far half of {t}, above the line he walks: a Tread.', 'From': t, 'Line': cut, 'Keep': 'above', 'Stack': stack},
        {'Name': t + 'NEAR', 'Note': 'Near half of the same face, below his line: passable, in front of what sinks.', 'From': t, 'Line': cut, 'Keep': 'below', 'Stack': stack},
        {'Name': l, 'Note': f'Grass along {t}\'s near edge, on its canvas.'},
    ]
    surface = [[2, gh - 2]] + [[min(max(x, 2), W - 2), round(y - gy)] for x, y in line] + [[W - 2, gh - 2]]
    level = [
        {'kind': 'sloped', 'Id': p.get('Id', f'ground {stem}'), 'Position': [x0, gy], 'Surfaces': [{'Vertices': surface}], 'TextureName': g, 'Scale': 1, 'Intent': 'Sloped'},
        {'kind': 'still', 'Id': p.get('Id', f'ground {stem}') + ' tread', 'Position': [x0, ty], 'TextureName': t + 'FAR', 'FrontTexture': l, 'Scale': 1, 'Intent': 'Still', 'Tread': True},
        {'kind': 'still', 'Id': p.get('Id', f'ground {stem}') + ' tread near', 'Position': [x0, ty], 'TextureName': t + 'NEAR', 'Scale': 1, 'Intent': 'Still', 'Passable': True},
    ]
    print(g, t + 'FAR/NEAR', l, 'x', x0, 'gy', gy, 'ty', ty, '(relief)')
    return {'stem': stem, 'x': x0, 'gy': gy, 'ty': ty, 'ground': g, 'tread': t, 'lip': l, 'line': [[x0 + x, y] for x, y in line], 'level': level}


if __name__ == '__main__':
    out = build(json.load(open(sys.argv[1], encoding='utf-8')))
    json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), indent=1)
