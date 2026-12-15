# -*- coding: utf-8 -*-
"""Finalise the ruleset:

1. The Republic no longer gets *duplicate* buildings.  All REP buildings are
   removed from the build (subset inf/veh/air) and every REP unit prerequisite
   is repointed at the stock soviet buildings / engine aliases, so ONE war
   factory / barracks / lab unlocks everything.
2. The Black Eagle gets its Fighter mission back: without Fighter=yes the
   plane cannot be given an attack order at all (it only flies around).
"""
import io
import re
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else r'D:\YURI\工作区\build\rulesmd.ini'
DST = sys.argv[2] if len(sys.argv) > 2 else r'D:\YURI\工作区\build\rulesmd_final.ini'

# REP building token -> stock equivalent / engine alias
MAP = {
    'REPPOWR': 'POWER',
    'REPHAND': 'BARRACKS',
    'REPWEAP': 'FACTORY',
    'REPTECH': 'TECH',
    'REPDEPT': 'NADEPT',
    'REPYARD': 'NAYARD',
    'REPREFN': 'NAREFN',
    'REPCNST': 'NACNST',
}

t = io.open(SRC, 'rb').read().decode('latin1')
lines = t.split('\r\n')
out, cur = [], None
changed = 0
for line in lines:
    m = re.match(r'^\[([^\]]+)\]', line)
    if m:
        cur = m.group(1).upper()
    if cur and cur.startswith('REP') and re.match(r'^Prerequisite=', line):
        head, val = line.split('=', 1)
        toks = [x.strip() for x in val.split(',') if x.strip()]
        new = []
        for tok in toks:
            new.append(MAP.get(tok.upper(), tok))
        line = head + '=' + ','.join(new)
        changed += 1
    out.append(line)
t = '\r\n'.join(out)
print('prerequisite lines repointed:', changed)

# Black Eagle: restore the fighter mission
m = re.search(r'(?m)^\[REPBEAG\]\r?$', t)
if m:
    e = t.find('\r\n[', m.end())
    body = t[m.end():e]
    if not re.search(r'(?m)^Fighter=', body):
        body = body.replace('\r\nGuardRange=', '\r\nFighter=yes\r\nGuardRange=', 1)
        if 'Fighter=yes' not in body:
            body = 'Fighter=yes' + body
        t = t[:m.end()] + body + t[e:]
        print('REPBEAG: Fighter=yes restored')
    else:
        print('REPBEAG already has Fighter')

io.open(DST, 'wb').write(t.encode('latin1'))
print('wrote', DST, len(t))

# report
tt = t.replace('\r\n', '\n')
print('REP building sections left:',
      [n for n in re.findall(r'(?m)^\[(REP[A-Z0-9]+)\]', tt)
       if 'Prerequisite' in tt.split('[' + n + ']')[1].split('\n[')[0]
       and 'Strength' in tt.split('[' + n + ']')[1].split('\n[')[0]])
