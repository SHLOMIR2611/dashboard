#!/usr/bin/env python3
"""bday_bake.py <index.html> <hr.xlsx> — bakes BDAY (active employees' birthdays) from the Datwise HR export.
Each row: [eid, name, 'DD/MM', birthYear, dept, division]."""
import sys, json, re, openpyxl
html, hr = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(hr, read_only=True).active
rows = list(ws.iter_rows(values_only=True)); h = rows[0]; ix = {k: i for i, k in enumerate(h)}
out = []
for r in rows[1:]:
    if r[ix['סטטוס']] != 'פעיל/ה': continue
    b = str(r[ix['תאריך לידה']] or '').strip()
    m = re.match(r'(\d{2})/(\d{2})/(\d{4})', b)
    if not m: continue
    name = ((r[ix['שם פרטי']] or '') + ' ' + (r[ix['שם משפחה']] or '')).strip()
    out.append([str(r[ix['מספר עובד/ת']] or '').lstrip('0'), name, m.group(1) + '/' + m.group(2), int(m.group(3)),
                r[ix['מחלקה']] or '', r[ix['חטיבה']] or ''])
s = open(html, encoding='utf-8').read()
blk = 'const BDAY=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'
if re.search(r'const BDAY=\[.*?\];', s, flags=re.S):
    s = re.sub(r'const BDAY=\[.*?\];', lambda _: blk, s, count=1, flags=re.S)
else:
    s = s.replace('/* BDAY_SLOT */', blk, 1)
open(html, 'w', encoding='utf-8').write(s)
print('BDAY', len(out))
