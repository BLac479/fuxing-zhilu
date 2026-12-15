# -*- coding: utf-8 -*-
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
LOW = {k.lower(): v for k, v in CSF_T.items()}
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


IDS = []
for line in io.open(r'D:\YURI\工作区\build\reachable.txt', encoding='utf-8'):
    m = re.match(r'^(\S+)\s+(.*?)\s+cost=', line)
    if m:
        IDS.append(m.group(1))

for i in IDS:
    d = sec(i) or {}
    ui = (d.get('uiname') or '').split(':', 1)
    csf = LOW.get(('name:' + ui[1].strip()).lower()) if len(ui) == 2 else None
    print(i.ljust(10), '|', (csf or d.get('name', '?')).ljust(26), '|', d.get('name', ''))
