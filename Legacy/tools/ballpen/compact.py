"""Writes a drawing's JSON back one op to a line, as the hand-made ones are: py tools/ballpen/compact.py art/ballpen/BP023LOG.json ..."""
import json
import sys


def compact(path):
    d = json.load(open(path, encoding='utf-8'))
    head = ',\n'.join(' %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in d.items() if k != 'Ops')
    ops = ',\n'.join('  ' + json.dumps(o, ensure_ascii=False) for o in d.get('Ops', []))
    open(path, 'w', encoding='utf-8', newline='\n').write('{\n' + head + ',\n "Ops": [\n' + ops + '\n ]\n}\n')


for p in sys.argv[1:]:
    compact(p)
