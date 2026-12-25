"""Carries a level that no script writes whole (L3, the test levels) from the old framing to the game's, once: floats.reframe.

Usage: py tools/inland/reframe.py <level.json>
The levels tools/levels writes are carried by kit.write as they are written, so this is only for the others. A level already
carried says so in its Framing and is left alone. Keeps the file's one-object-a-line style, as shift.py and lower.py do.
"""
import copy
import io
import json
import re
import sys

import floats
from shift import fmt


def main(path):
    text = io.open(path, encoding='utf-8-sig', newline='').read()
    before = json.loads(text)
    after = copy.deepcopy(before)
    moved = floats.reframe(after)
    if not moved and before.get('Framing') == floats.FEET:
        print(path, 'is already in the', floats.FEET, 'framing')
        return
    #--- Each world object's own line is rewritten where it moved; they come in the file's order.
    changed = [b for a, b in zip(before['WorldObjects'], after['WorldObjects']) if a != b]
    was = [a for a, b in zip(before['WorldObjects'], after['WorldObjects']) if a != b]
    out, k = [], 0
    for line in text.split('\n'):
        m = re.match(r'^(\s*)(\{ ".*\})(,?)(\r?)$', line)
        if m and k < len(was) and json.loads(m.group(2)) == was[k]:
            line = m.group(1) + fmt(changed[k]) + m.group(3) + m.group(4)
            k += 1
        out.append(line)
    if k != len(was):
        raise SystemExit('%d of %d moved objects were not found on a line of their own; nothing written' % (len(was) - k, len(was)))
    s = '\n'.join(out)
    mark = re.search(r'\n(\s*)"TopY": [^\n]*?,(\r?)\n', s) or re.search(r'\n(\s*)"PlayerStart": [^\n]*?,(\r?)\n', s)
    s = s[:mark.end()] + '%s"Framing": %d,%s\n' % (mark.group(1), floats.FEET, mark.group(2)) + s[mark.end():]
    if json.loads(s) != after:
        raise SystemExit('the rewritten file does not read back as the carried level; nothing written')
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    print(path, 'carried:', moved, 'moved')


if __name__ == '__main__':
    main(sys.argv[1])
