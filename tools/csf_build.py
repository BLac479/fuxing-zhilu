# -*- coding: utf-8 -*-
"""Add the Republic labels to the localized YR string table.

The CSF format used by RA2/YR:
    header : ' FSC' + version(3) + numLabels + numValues + language + ?
    label  : ' LBL' + flags(4) + nameLen(4) + name
    value  : ' RTS'/'WRTS' + charCount(4) + bitwise-NOT UTF-16LE data [+ extraLen + extra]
"""

import io
import struct
import sys

sys.path.insert(0, r'D:\YURI\_extract')
import mixlib

SRC_MIX = r'D:\YURI\RA2YR\langmd.mix'
SRC_INDEX = 2
OUT_CSF = r'D:\YURI\工作区\build\ra2.csf'


def read_csf(blob):
    assert blob[:4] == b' FSC', blob[:4]
    ver, numlabels, numvalues, lang, extra = struct.unpack_from('<IIIII', blob, 4)
    p = 24
    items = []
    for _ in range(numlabels):
        assert blob[p:p + 4] == b' LBL', (p, blob[p:p + 8])
        flags, namelen = struct.unpack_from('<II', blob, p + 4)
        name = blob[p + 12:p + 12 + namelen]
        p += 12 + namelen
        values = []
        if flags & 1:
            while True:
                vtag = blob[p:p + 4]
                clen = struct.unpack_from('<I', blob, p + 4)[0]
                p += 8
                if vtag == b' RTS':
                    data = blob[p:p + clen * 2]
                    p += clen * 2
                    values.append((b' RTS', data, None))
                elif vtag == b'WRTS':
                    data = blob[p:p + clen * 2]
                    p += clen * 2
                    elen = struct.unpack_from('<I', blob, p)[0]
                    extra_data = blob[p + 4:p + 4 + elen]
                    p += 4 + elen
                    values.append((b'WRTS', data, extra_data))
                else:
                    raise ValueError(f'bad value tag {vtag!r} @ {p}')
                if not (flags & 2):
                    break
        items.append((name, flags, values))
    return (ver, numlabels, numvalues, lang, extra), items, blob[24:p], p


def encode_value(name, flags, values):
    out = bytearray()
    out += b' LBL'
    out += struct.pack('<II', flags, len(name))
    out += name
    for tag, data, extra in values:
        out += tag
        out += struct.pack('<I', len(data) // 2)
        out += data
        if tag == b'WRTS':
            out += struct.pack('<I', len(extra))
            out += extra
    return bytes(out)


def encode_csf(hdr, items):
    ver, numlabels, numvalues, lang, extra = hdr
    body = bytearray()
    for name, flags, values in items:
        body += encode_value(name, flags, values)
    head = bytearray(b' FSC')
    head += struct.pack('<IIIII', ver, len(items), len(items), lang, extra)
    return bytes(head) + bytes(body)


def not_utf16(text):
    raw = text.encode('utf-16-le')
    return bytes(255 - b for b in raw)


def main():
    m = mixlib.Mix(SRC_MIX)
    blob = m.read(SRC_INDEX)
    hdr, items, tail, endp = read_csf(blob)
    print('parsed labels:', len(items), 'consumed', endp, '/', len(blob))

    # round trip check
    rebuilt = encode_csf(hdr, items)
    if rebuilt != blob:
        diff = next(i for i in range(min(len(rebuilt), len(blob))) if rebuilt[i] != blob[i])
        print(f'ROUND TRIP MISMATCH at {diff}: built {len(rebuilt)} vs src {len(blob)}')
        print('  src ', blob[max(0, diff - 40):diff + 40])
        print('  built', rebuilt[max(0, diff - 40):diff + 40])
        raise SystemExit(1)
    print('round trip exact: OK')

    add = [
        ('Name:Republic', '共和國'),
        ('LoadBrief:Republic',
         '共和國結合了盟軍與蘇聯的科技，擁有專屬的步兵、裝甲部隊與海軍，'
         '並可生產核彈發射井、超時空傳送儀與天氣控制器。'),
        ('LoadBriefShort:Republic', '共和國陣營擁有獨立的科技樹。'),
        ('Name:REPPLA', '解放軍'),
    ]
    existing = {n for n, _, _ in items}
    for name, text in add:
        if name in existing:
            print('label already present, skipping:', name)
            continue
        items.append((name.encode('ascii'), 1, [(b' RTS', not_utf16(text), None)]))
        print('added', name, '=', text)

    out = encode_csf(hdr, items)
    io.open(OUT_CSF, 'wb').write(out)
    print('wrote', OUT_CSF, len(out), 'bytes')

    # self check: re-read what was written
    hdr2, items2, _, _ = read_csf(io.open(OUT_CSF, 'rb').read())
    print('verify labels:', len(items2), 'header:', hdr2)
    for name, text in add:
        i = next(i for i, it in enumerate(items2) if it[0] == name.encode('ascii'))
        data = items2[i][2][0][1]
        got = bytes(255 - b for b in data).decode('utf-16-le')
        print('  ', name, '->', got, 'OK' if got == text else 'MISMATCH')


if __name__ == '__main__':
    main()
