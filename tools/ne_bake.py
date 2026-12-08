#!/usr/bin/env python3
"""A143: ne_bake.py <index.html> <hr.xlsx> <comp.xlsx> DD/MM/YYYY
Rebuilds the "עובדים חדשים" data from the native Datwise exports:
  NE  = active employees who started this month
  NE3 = started since the 1st of the month two months back
  NE6 = started since 01/10/2024 (the tab's full range)
  MISS_NEW = eids in NE6 without a passed "הדרכת בטיחות לעובד חדש"
and the ST fields new_this_month / new_3m / new_6m / missing_new_count.
missing       = Datwise lists "הדרכת בטיחות לעובד חדש" as a requirement for the employee and none of those rows is passed (עבר/ה).
                A157: with no such requirement row, the employee is NOT missing only if Datwise shows a passed
                "הדרכת בטיחות כלל מפעלית שנתי" (Datwise counts the new-employee training toward it, so it has no row of
                its own); with no requirement row and no passed annual training the employee stays missing.
missing_tofes = the employee has a "טופס 1" requirement in Datwise and none of them is passed
Contractors (סקטור קבלנים / חברת שירות-קבלן) are left out, like everywhere else in the dashboard."""
import sys, re, json, datetime, openpyxl

html, hr, comp, today = sys.argv[1:5]
T = datetime.datetime.strptime(today, '%d/%m/%Y')
def D(x):
    try: return datetime.datetime.strptime(str(x).strip()[:10], '%d/%m/%Y')
    except Exception: return None
def rows(p):
    ws = openpyxl.load_workbook(p, read_only=True).active
    R = list(ws.iter_rows(values_only=True)); H = R[0]
    ix = {k: i for i, k in enumerate(H) if k}
    return R[1:], (lambda r, k: '' if r[ix[k]] is None else str(r[ix[k]]).strip())
eidn = lambda x: str(x or '').strip().lstrip('0')

NEW_T = 'הדרכת בטיחות לעובד חדש'
is_tofes = lambda t: t.startswith('טופס 1') or 'טופס 1' in t and 'עובד חדש' in t
C, cg = rows(comp)
newemp = {}; newreq = {}; annual_ok = {}; tofes_req = {}; tofes_ok = {}
for r in C:
    k = eidn(cg(r, 'מספר עובד/ת')); t = cg(r, 'נושא'); ok = cg(r, 'סטטוס משתתף') == 'עבר/ה'
    if t == 'הדרכת בטיחות כלל מפעלית שנתי' and ok: annual_ok[k] = True
    if t == NEW_T:
        newreq[k] = True
        if ok: newemp[k] = True
    if is_tofes(t):
        tofes_req[k] = True
        if ok: tofes_ok[k] = True

H, hg = rows(hr)
m0 = datetime.datetime(T.year, T.month, 1)
y, m = T.year, T.month - 2
while m < 1: m += 12; y -= 1
m3 = datetime.datetime(y, m, 1); m6c = datetime.datetime(2024, 10, 1)
six = T - datetime.timedelta(days=183)
L = []
for r in H:
    if hg(r, 'סטטוס') != 'פעיל/ה': continue
    if hg(r, 'סקטור') == 'קבלנים' or hg(r, 'חברת שירות / קבלן'): continue
    sd = D(hg(r, 'תאריך תחילת עבודה'))
    if not sd or sd < m6c: continue
    k = eidn(hg(r, 'מספר עובד/ת'))
    L.append({'name': (hg(r, 'שם פרטי') + ' ' + hg(r, 'שם משפחה')).strip(), 'eid': k,
              'division': hg(r, 'חטיבה'), 'dept': hg(r, 'מחלקה'), 'manager': hg(r, 'מנהל/ת'),
              'start_date': sd.strftime('%d/%m/%Y'), 'missing': not newemp.get(k) and (newreq.get(k) or not annual_ok.get(k)),
              'missing_tofes': bool(tofes_req.get(k) and not tofes_ok.get(k)),
              'present': hg(r, 'נוכחות') == 'נוכח', 'role': hg(r, 'תפקיד ראשי'), '_sd': sd})
L.sort(key=lambda e: (-e['_sd'].timestamp(), e['name']))
pick = lambda c: [{k: v for k, v in e.items() if k != '_sd'} for e in L if e['_sd'] >= c]
NE, NE3, NE6 = pick(m0), pick(m3), pick(m6c)
MISS = [e['eid'] for e in NE6 if e['missing']]
last6 = [e for e in L if e['_sd'] >= six]

s = open(html, encoding='utf-8').read()
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
for name, val in (('NE', NE), ('NE3', NE3), ('NE6', NE6), ('MISS_NEW', MISS)):
    s, n = re.subn(r'\nconst ' + name + r' = \[.*?\];\n', lambda _: '\nconst ' + name + ' = ' + J(val) + ';\n', s, count=1, flags=re.S)
    assert n == 1, name
m = re.search(r'const ST = (\{.*?\});', s); st = json.loads(m.group(1))
st.update(new_this_month=len(NE), new_3m=len(NE3), new_6m=len(last6), missing_new_count=sum(e['missing'] for e in last6))
s = s[:m.start(1)] + J(st) + s[m.end(1):]
open(html, 'w', encoding='utf-8').write(s)
print(json.dumps({'NE': len(NE), 'NE3': len(NE3), 'NE6': len(NE6), 'missing': len(MISS),
                  'missing_tofes': sum(e['missing_tofes'] for e in NE6), 'new_6m': len(last6)}, ensure_ascii=False))
