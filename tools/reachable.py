# -*- coding: utf-8 -*-
"""Reachability for the Republic: which buildings can actually be built,
starting from the soviet construction yard."""
import io
import re

RULES = r'D:\YURI\RA2YR\rulesmd.ini'
t = io.open(RULES, 'rb').read().decode('latin1').replace('\r\n', '\n')


def sec(n):
    m = re.search(r'(?m)^\[' + n + r'\]\s*$', t)
    if not m:
        return None
    e = t.find('\n[', m.end())
    d = {}
    for line in t[m.end():e].split('\n'):
        s = line.split(';')[0].strip()
        if '=' in s:
            k, v = s.split('=', 1)
            d[k.strip().lower()] = v.strip()
    return d


def typelist(name):
    m = re.search(r'(?m)^\[' + name + r'\]\s*$', t, re.I)
    e = t.find('\n[', m.end())
    out = []
    for line in t[m.end():e].split('\n'):
        s = line.split(';')[0].strip()
        if '=' in s:
            v = s.split('=', 1)[1].strip()
            if v:
                out.append(v)
    return out


gen = sec('General')
aliases = {
    'POWER': gen['prerequisitepower'].split(','),
    'RADAR': gen['prerequisiteradar'].split(','),
    'BARRACKS': gen['prerequisitebarracks'].split(','),
    'PROC': gen['prerequisiteproc'].split(','),
    'TECH': gen['prerequisitetech'].split(','),
    'FACTORY': gen['prerequisitefactory'].split(','),
}


def rep_ownable(d):
    if 'Confederation' not in d.get('owner', '').split(','):
        return False
    if 'Confederation' in d.get('forbiddenhouses', '').split(','):
        return False
    rh = d.get('requiredhouses', '')
    if rh and 'Confederation' not in rh.split(','):
        return False
    return True


def ok_tokens(d, avail):
    for tok in [x.strip() for x in d.get('prerequisite', '').split(',') if x.strip()]:
        if tok.upper() in aliases:
            if not any(a in avail for a in aliases[tok.upper()]):
                return False
        elif tok not in avail:
            return False
    return True


blds = {b: sec(b) for b in typelist('BuildingTypes')}
units = {}
for lst in ('InfantryTypes', 'VehicleTypes', 'AircraftTypes'):
    for u in typelist(lst):
        units[u] = sec(u)

avail = {'NACNST'}
changed = True
while changed:
    changed = False
    for b, d in blds.items():
        if b in avail or not d:
            continue
        if not rep_ownable(d):
            continue
        if d.get('techlevel', '10') == '-1':
            continue
        if b == 'NACNST':
            continue
        if ok_tokens(d, avail):
            avail.add(b)
            changed = True

print('=== BUILDINGS the Republic can reach (in build order) ===')
def sortkey(b):
    d = blds[b]
    return (int(d.get('techlevel', '10') or 10), d.get('name', ''))

for b in sorted(avail, key=sortkey):
    d = blds[b]
    print(f'{b:10s} {d.get("name",""):42s} cost={d.get("cost","-"):>5s} prereq={d.get("prerequisite","-"):26s} tech={d.get("techlevel","-"):>3s}')

print()
print('=== UNITS the Republic can reach ===')
for u, d in sorted(units.items()):
    if not d or not rep_ownable(d):
        continue
    if d.get('techlevel', '10') == '-1':
        continue
    if not ok_tokens(d, avail):
        continue
    print(f'{u:10s} {d.get("name",""):42s} cost={d.get("cost","-"):>5s} prereq={d.get("prerequisite","-"):26s} tech={d.get("techlevel","-"):>3s}')

print()
print('reachable building count:', len(avail))
