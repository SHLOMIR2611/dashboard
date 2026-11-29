"""Bake the Datwise "ציוד מגן - פערים" export (Equipment/Default223.aspx, radio "פערים")
into index.html as const PPE_GAPS, shown under עובדים חדשים › פערי ציוד מגן אישי.
usage: python3 tools/ppe_gaps_bake.py <index.html> <Protective equipment - gaps.xlsx> "DD/MM/YYYY HH:MM"
ID numbers and phone numbers are deliberately NOT baked (the dashboard is emailed)."""
import sys, re, json, openpyxl
P, X, ASOF = sys.argv[1:4]
ws = openpyxl.load_workbook(X, data_only=True).active
hdr = None; rows = []
for r in ws.iter_rows(values_only=True):
    if hdr is None:
        if r and 'שם פרטי' in r: hdr = [str(c or '').strip() for c in r]
        continue
    if not r or not r[hdr.index('שם פרטי')]: continue
    g = lambda k: ('' if r[hdr.index(k)] is None else str(r[hdr.index(k)]).strip())
    rows.append({'eid': g('מספר עובד/ת'), 'name': (g('שם פרטי') + ' ' + g('שם משפחה')).strip(),
                 'dept': g('מחלקה'), 'item': g('פריט ציוד'), 'req': g('כמות נדרשת'),
                 'got': g('כמות שהוקצתה'), 'last': g('תאריך הנפקה אחרון'),
                 'exp': g('פקיעת תוקף'), 'status': g('סטטוס')})
data = 'var PPE_GAPS = ' + json.dumps({'asof': ASOF, 'rows': rows}, ensure_ascii=False) + ';'
s = open(P, encoding='utf-8').read()
s, n = re.subn(r'var PPE_GAPS = \{.*?\};', lambda m: data, s, count=1, flags=re.S)
if not n: raise SystemExit('PPE_GAPS const not found')
open(P, 'w', encoding='utf-8').write(s)
print(len(rows), 'rows,', len({x['eid'] for x in rows}), 'employees')
