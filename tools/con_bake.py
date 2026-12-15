#!/usr/bin/env python3
"""A183: מוסיף לדאשבורד עובדי קבלן שביצעו הדרכות נבחרות (כרגע: רענון מלגזנים).
שימוש: python3 tools/con_bake.py <index.html> <_dw_comp.xlsx>
קורא את קובץ הכשירויות של Datwise, לוקח שורות שיש בהן "חברת שירות / קבלן",
ושומר אותן בקבוע CON_TRN = {קטגוריה: {נושא: [{name, eid, company, date, expiry}]}}."""
import sys, re, json, openpyxl

SUBJECTS = ['הדרכת רענון מלגזנים']

def main(html_path, xlsx_path):
    rows = list(openpyxl.load_workbook(xlsx_path, read_only=True).active.iter_rows(values_only=True))
    hdr = [str(c or '').strip() for c in rows[0]]
    ix = {h: i for i, h in enumerate(hdr)}
    def g(r, h):
        v = r[ix[h]] if h in ix and ix[h] < len(r) else ''
        return '' if v is None else str(v).strip()
    out = {}
    seen = set()
    for r in rows[1:]:
        comp = g(r, 'חברת שירות / קבלן')
        subj = g(r, 'נושא')
        if not comp or subj not in SUBJECTS or g(r, 'סטטוס') != 'פעיל/ה':
            continue
        if g(r, 'סטטוס משתתף') not in ('עבר/ה', ''):
            continue
        name = (g(r, 'שם פרטי') + ' ' + g(r, 'שם משפחה')).strip()
        eid = g(r, 'מספר עובד/ת') or g(r, 'מספר ת.ז. / דרכון')
        key = (subj, eid)
        if key in seen:
            continue
        seen.add(key)
        cat = g(r, 'קטגוריה') or 'הדרכות'
        out.setdefault(cat, {}).setdefault(subj, []).append({
            'name': name, 'eid': eid, 'company': comp.replace("''", '"'),
            'date': g(r, 'תאריך'), 'expiry': g(r, 'תאריך פקיעת תוקף')})
    s = open(html_path, encoding='utf-8').read()
    line = 'const CON_TRN = ' + json.dumps(out, ensure_ascii=False) + ';'
    if re.search(r'^const CON_TRN = .*;$', s, flags=re.M):
        s = re.sub(r'^const CON_TRN = .*;$', lambda m: line, s, count=1, flags=re.M)
    else:
        i = s.index('const CD_DONE_LIST = ')
        s = s[:i] + line + '\n' + s[i:]
    open(html_path, 'w', encoding='utf-8').write(s)
    n = sum(len(v) for c in out.values() for v in c.values())
    print('contractors:', n, {k: {kk: len(vv) for kk, vv in v.items()} for k, v in out.items()})

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
