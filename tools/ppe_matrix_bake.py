#!/usr/bin/env python3
"""Bake the PPE matrix Excel into PPEI_DATA (Form 2) in index.html.
usage: ppe_matrix_bake.py <index.html> <matrix.xlsx>
Item names, groups and pictures stay as they are in index.html; SKUs, stations and
requirements come from the sheet. Stops if the sheet has an item column it does not know."""
import sys, re, json, openpyxl
SHEET = 'מקצועי- מטריצת תפקידים- ייצור'
# sheet header -> item name on the form, only where the two differ
NAME = {'נעלי בטיחות O2': 'נעל עבודה O2 (ללא כיפת מגן)', 'נעלי בטיחות S3': 'נעל בטיחות S3 (כיפת מגן + רפידה)',
        'מגפי בטיחות S5': 'מגפיים S5 (עבודת שטח / חומ"ס)', 'חלוק (שלם הפוך)': 'חלוק (שלם הפוך) - פיילוט'}
cl = lambda x: ' '.join(str(x if x is not None else '').split())
html, xlsx = sys.argv[1:3]
src = open(html, encoding='utf-8', newline='').read()
mark = 'const PPEI_DATA = '
a = src.index(mark) + len(mark)
old, n = json.JSONDecoder().raw_decode(src[a:])
items = [dict(x) for x in old['items']]
idx = {x['n']: i for i, x in enumerate(items)}
ws = openpyxl.load_workbook(xlsx, data_only=True)[SHEET]
cols, skus = {}, {}
for c in ws[2][4:]:
    if not cl(c.value): continue
    nm = NAME.get(cl(c.value), cl(c.value))
    if nm not in idx: sys.exit('unknown item column: ' + nm)
    cols[c.column - 1] = idx[nm]
    s = cl(ws.cell(1, c.column).value)
    if s and s != 'פיילוט': skus[idx[nm]] = s
if set(cols.values()) != set(range(len(items))): sys.exit('items missing from the sheet: %s' % [items[i]['n'] for i in set(range(len(items))) - set(cols.values())])
for i, x in enumerate(items):
    if x['s'] != skus.get(i, ''): print('SKU %s: %s -> %s' % (x['n'], x['s'] or '-', skus.get(i, '-')))
    x['s'] = skus.get(i, '')
st, by, depts = [], {}, []
strip = lambda x: re.sub(r'^מחלקת\s*', '', x)
for r in ws.iter_rows(min_row=3):
    v = [c.value for c in r]
    dv, dp, sb, nm = map(cl, v[:4])
    if not (dv or dp or sb or nm): continue
    if not dp and sb.startswith('מחלקת '): dp = sb
    if not dp:
        print('row %d skipped, no department: %s' % (r[0].row, nm)); continue
    if sb == 'ללא': sb = ''
    nm = nm or re.sub(r'^תת מחלקת\s*', '', sb)
    p = {k for i, k in cols.items() if cl(v[i]).lower() == 'v'}
    dc = strip(dp); d = dv + ' – ' + dc
    if d not in depts: depts.append(d)
    key = (d, sb, nm)
    if key in by:
        print('row %d merged into an earlier row: %s%s' % (r[0].row, nm, '' if set(by[key]['p']) == p else ' (items differ, union taken)'))
        by[key]['p'] = sorted(set(by[key]['p']) | p); continue
    by[key] = {'d': d, 'v': dv, 'n': nm, 'p': sorted(p), 'sb': sb, 'dc': dc}
    st.append(by[key])
new = {'items': items, 'st': st, 'depts': depts, 'src': old['src']}
open(html, 'w', encoding='utf-8', newline='').write(src[:a] + json.dumps(new, ensure_ascii=False, separators=(',', ':')) + src[a + n:])
print('stations %d -> %d, departments %d -> %d' % (len(old['st']), len(st), len(old['depts']), len(depts)))
