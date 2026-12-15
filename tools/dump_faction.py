# -*- coding: utf-8 -*-
"""Dump every building / unit the Republic can build, with details."""
import io
import re
import struct

RULES = r'D:\YURI\RA2YR\rulesmd.ini'
CSF = r'D:\YURI\RA2YR\ra2md.csf'


def read_csf(path):
    blob = io.open(path, 'rb').read()
    _, n, _, _, _ = struct.unpack_from('<IIIII', blob, 4)
    p, out = 24, {}
    for _ in range(n):
        flags, namelen = struct.unpack_from('<II', blob, p + 4)
        name = blob[p + 12:p + 12 + namelen].decode('ascii', 'replace')
        p += 12 + namelen
        if flags & 1:
            vtag = blob[p:p + 4]
            clen = struct.unpack_from('<I', blob, p + 4)[0]
            p += 8
            data = blob[p:p + clen * 2]
            p += clen * 2
            out[name] = bytes(255 - b for b in data).decode('utf-16-le', 'replace')
            if vtag == b'WRTS':
                elen = struct.unpack_from('<I', blob, p)[0]
                p += 4 + elen
    return out


CSF_T = read_csf(CSF)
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


def cname(d):
    ui = (d.get('uiname') or '').split(':', 1)
    if len(ui) == 2:
        val = CSF_T.get(ui[1].strip())
        if val:
            return val
    return d.get('name', '?')

# who can build it for the Republic
OWNER_OK = 'Confederation'


def rep_can(d):
    own = d.get('owner', '')
    if OWNER_OK not in own.split(','):
        return False
    fh = d.get('forbiddenhouses', '')
    if OWNER_OK in fh.split(','):
        return False
    rh = d.get('requiredhouses', '')
    if rh and OWNER_OK not in rh.split(','):
        return False
    return True


print('########## BUILDINGS ##########')
for b in typelist('BuildingTypes'):
    d = sec(b)
    if not d or not rep_can(d):
        continue
    print('|', b, '|', cname(d), '|', d.get('cost', '-'), '|', d.get('strength', '-'), '|',
          d.get('power', '-'), '|', d.get('prerequisite', '-'), '|', d.get('techlevel', '-'), '|')

print('########## INFANTRY ##########')
for b in typelist('InfantryTypes'):
    d = sec(b)
    if not d or not rep_can(d):
        continue
    print('|', b, '|', cname(d), '|', d.get('cost', '-'), '|', d.get('strength', '-'), '|',
          d.get('speed', '-'), '|', d.get('prerequisite', '-'), '|', d.get('techlevel', '-'), '|')

print('########## VEHICLES ##########')
for b in typelist('VehicleTypes'):
    d = sec(b)
    if not d or not rep_can(d):
        continue
    print('|', b, '|', cname(d), '|', d.get('cost', '-'), '|', d.get('strength', '-'), '|',
          d.get('speed', '-'), '|', d.get('prerequisite', '-'), '|', d.get('techlevel', '-'), '|')

print('########## AIRCRAFT ##########')
for b in typelist('AircraftTypes'):
    d = sec(b)
    if not d or not rep_can(d):
        continue
    print('|', b, '|', cname(d), '|', d.get('cost', '-'), '|', d.get('strength', '-'), '|',
          d.get('speed', '-'), '|', d.get('prerequisite', '-'), '|', d.get('techlevel', '-'), '|')
