# -*- coding: utf-8 -*-
"""Validate the generated rulesmd.ini (Republic takes over the Cuba slot)."""
import io
import re

ORIG = r'D:\YURI\_extract\orig\rulesmd.ini'
NEW = r'D:\YURI\工作区\build\rulesmd.ini'
ART = r'D:\YURI\_extract\orig\artmd.ini'

errors = []
warns = []


def parse(path):
    text = io.open(path, encoding='latin1').read()
    out, order = {}, []
    cur = None
    dup = []
    for line in text.split('\n'):
        line = line.rstrip('\r')
        m = re.match(r'^\[([^\]]+)\]\s*(?:;.*)?$', line)
        if m:
            cur = m.group(1).upper()
            if cur in out:
                dup.append(cur)
            out[cur] = []
            order.append(cur)
        elif cur is not None:
            out[cur].append(line)
    return out, order, dup


def kv(body):
    d = {}
    for line in body:
        line = line.split(';')[0].strip()
        if '=' in line:
            k, v = line.split('=', 1)
            d[k.strip().lower()] = v.strip()
    return d


orig, _, _ = parse(ORIG)
new, new_order, new_dups = parse(NEW)
art, _, _ = parse(ART)
_, _, orig_dups = parse(ORIG)

for d in sorted(set(new_dups) - set(orig_dups)):
    errors.append(f'duplicate section introduced: [{d}]')

# ---------------------------------------------------------------- structure
for name in ['GENERAL', 'COUNTRIES', 'SIDES', 'AI', 'BUILDINGTYPES', 'INFANTRYTYPES',
             'VEHICLETYPES', 'AIRCRAFTTYPES', 'SUPERWEAPONTYPES', 'WARHEADS', 'CONFEDERATION']:
    if name not in new:
        errors.append(f'missing required section [{name}]')

# sections that may legitimately differ
ALLOWED = {'GENERAL', 'COUNTRIES', 'SIDES', 'AI', 'BUILDINGTYPES', 'INFANTRYTYPES',
           'VEHICLETYPES', 'AIRCRAFTTYPES', 'CONFEDERATION', 'HORV'}


def sig(body, ignore_owner=False):
    out = []
    for line in body:
        code = line.split(';')[0].strip()
        if not code:
            continue
        if ignore_owner and re.match(r'^(owner|forbiddenhouses)\s*=', code, re.I):
            continue
        out.append(code.lower())
    return out


changed = []
for name, body in orig.items():
    if name in ALLOWED:
        continue
    if sig(new.get(name), True) != sig(body, True):
        changed.append(name)
if changed:
    errors.append(f'original sections modified beyond Owner lists: {changed[:10]}')

# ---------------------------------------------------------------- countries
cd = {}
countries = {}
for line in new['COUNTRIES']:
    line = line.split(';')[0].strip()
    m = re.match(r'^(\d+)\s*=\s*(\S+)', line)
    if m:
        countries[int(m.group(1))] = m.group(2)
expect = {0: 'Americans', 1: 'Alliance', 2: 'French', 3: 'Germans', 4: 'British',
          5: 'Africans', 6: 'Arabs', 7: 'Confederation', 8: 'Russians', 9: 'YuriCountry',
          10: 'GDI', 11: 'Nod', 12: 'Neutral', 13: 'Special'}
if countries != expect:
    errors.append(f'country list wrong: {countries}')

rep = kv(new['CONFEDERATION'])
if rep.get('side') != 'Nod':
    errors.append(f'[Confederation] Side={rep.get("side")} (expected Nod)')
if rep.get('multiplay') != 'yes':
    errors.append('[Republic] Multiplay not yes')
if rep.get('uiname') != 'Name:Republic':
    errors.append(f'[Confederation] UIName={rep.get("uiname")}')

nod = next((l for l in new['SIDES'] if re.match(r'^\s*Nod\s*=', l, re.I)), '')
if 'Confederation' not in nod:
    errors.append(f'[Sides] Nod does not list Confederation: {nod.strip()}')

# ---------------------------------------------------------------- leftovers
left = []
for name, body in new.items():
    if name.startswith('REP') or name in ('COUNTRIES', 'SIDES', 'CONFEDERATION', 'GENERAL', 'AI',
                                            'SMCV', 'NACNST', 'NAREFN', 'NAPOWR', 'NAMISL'):
        continue
    d = kv(body)
    if 'confederation' not in (d.get('owner') or '').lower():
        continue
    if d.get('techlevel', '') == '-1':
        continue
    if 'confederation' not in (d.get('forbiddenhouses') or '').lower():
        left.append(name)
if left:
    errors.append(f'objects the Republic can still build: {sorted(set(left))[:12]}')

# ------------------------------------------- republic objects keep the chain
def type_list(name):
    d = {}
    for line in new[name]:
        line = line.split(';')[0].strip()
        m = re.match(r'^(\d+)\s*=\s*(\S+)', line)
        if m:
            d[m.group(2).upper()] = int(m.group(1))
    return d


bt = type_list('BUILDINGTYPES')
it = type_list('INFANTRYTYPES')
vt = type_list('VEHICLETYPES')
at = type_list('AIRCRAFTTYPES')

WEAPONS = {'REPAEGISMISSILE', 'REPAEGISLAUNCHER', 'REPAEGISLAUNCHERE', 'REPSIEGEMISSILE',
           'REPMAVERICK2', 'REPMAVERICK2E'}
REP_OBJS = [x for x in re.findall(r'(?m)^\[(REP[A-Z0-9]+)\]', '\n'.join(
    l for name in new_order for l in [f'[{name}]']))
    if x]
# simpler: scan the raw text
raw = io.open(NEW, encoding='latin1').read()
REP_OBJS = [x for x in re.findall(r'(?m)^\[(REP[A-Z0-9]+)\]', raw) if x not in WEAPONS]

BUILDINGS = [o for o in REP_OBJS if o in bt]
INFANTRY = [o for o in REP_OBJS if o in it]
VEHICLES = [o for o in REP_OBJS if o in vt]
AIRCRAFT = [o for o in REP_OBJS if o in at]
unreg = [o for o in REP_OBJS if o not in bt and o not in it and o not in vt and o not in at]
if unreg:
    errors.append(f'objects not registered in any type list: {unreg}')

alias = {
    'POWER': [x.strip().upper() for x in kv(new['GENERAL']).get('prerequisitepower', '').split(',')],
    'RADAR': [x.strip().upper() for x in kv(new['GENERAL']).get('prerequisiteradar', '').split(',')],
    'BARRACKS': [x.strip().upper() for x in kv(new['GENERAL']).get('prerequisitebarracks', '').split(',')],
    'PROC': [x.strip().upper() for x in kv(new['GENERAL']).get('prerequisiteproc', '').split(',')],
    'TECH': [x.strip().upper() for x in kv(new['GENERAL']).get('prerequisitetech', '').split(',')],
    'FACTORY': [x.strip().upper() for x in kv(new['GENERAL']).get('prerequisitefactory', '').split(',')],
}

for o in REP_OBJS:
    d = kv(new[o])
    if d.get('owner') != 'Confederation':
        errors.append(f'[{o}] Owner={d.get("owner")}')
    if 'requiredhouses' in d or 'forbiddenhouses' in d:
        errors.append(f'[{o}] still carries RequiredHouses/ForbiddenHouses')
    for tok in [x.strip().upper() for x in d.get('prerequisite', '').split(',') if x.strip()]:
        if tok in alias:
            continue
        if tok not in bt:
            errors.append(f'[{o}] unknown prerequisite {tok}')
    for k in ('primary', 'secondary', 'eliteprimary', 'elitesecondary',
              'occupyweapon', 'eliteoccupyweapon'):
        w = d.get(k, '').upper()
        if w and w not in new:
            errors.append(f'[{o}] missing weapon/object [{w}] ({k})')
    for k in ('spawns', 'freeunit', 'powersunit', 'deploysinto', 'undeploysinto'):
        v = d.get(k, '').upper()
        if v and v not in new and not (k == 'spawns' and v in at):
            errors.append(f'[{o}] bad {k}={v}')
    for k in ('superweapon', 'superweapon2'):
        if k in d and not any(d[k].upper() in l.upper() for l in new['SUPERWEAPONTYPES']):
            errors.append(f'[{o}] {k} {d[k]} not registered')

# ---------------------------------------------------------------- reachability
avail = {'NACNST', 'NAREFN', 'NAPOWR', 'NAMISL'}
changed_any = True
while changed_any:
    changed_any = False
    for o in REP_OBJS:
        if o in avail:
            continue
        d = kv(new[o])
        ok = True
        for tok in [x.strip().upper() for x in d.get('prerequisite', '').split(',') if x.strip()]:
            if tok in alias:
                if not (set(alias[tok]) & avail):
                    ok = False
                    break
            elif tok not in avail:
                ok = False
                break
        if ok:
            avail.add(o)
            changed_any = True
unreachable = [o for o in REP_OBJS if o not in avail]
if unreachable:
    errors.append(f'unreachable: {unreachable}')

# ---------------------------------------------------------------- cameo
no_cameo = []
for o in REP_OBJS:
    d = kv(new[o])
    img = (d.get('image') or o).upper()
    ab = art.get(img)
    if ab is None:
        no_cameo.append((o, img, 'no art'))
        continue
    ad = {}
    seen = 0
    cur = img
    while True:
        blk = art.get(cur)
        if blk is None:
            break
        for line in blk:
            line = line.split(';')[0].strip()
            if '=' in line:
                k, v = line.split('=', 1)
                ad.setdefault(k.strip().lower(), v.strip())
        if 'cameo' in ad or 'image' not in ad or seen > 4:
            break
        cur = ad['image'].upper()
        seen += 1
    if 'cameo' not in ad:
        no_cameo.append((o, img, 'no cameo'))
if no_cameo:
    warns.append(f'without sidebar cameo: {no_cameo}')

gd = kv(new['GENERAL'])
for k in ['baseunit', 'harvesterunit', 'padaircraft', 'shipyard', 'repairbay',
          'prerequisitepower', 'prerequisiteradar', 'prerequisitebarracks',
          'prerequisiteproc', 'prerequisitetech', 'prerequisitefactory']:
    if k not in gd:
        errors.append(f'[General] missing {k}')
print('BASEUNIT =', gd.get('baseunit'))

print(f'buildings={len(BUILDINGS)} infantry={len(INFANTRY)} vehicles={len(VEHICLES)} aircraft={len(AIRCRAFT)}')
print('unreachable:', unreachable)
print('warnings:', len(warns))
for w in warns:
    print('  WARN', w)
print('errors:', len(errors))
for e in errors:
    print('  ERR ', e)
print('OK' if not errors else 'FAILED')
