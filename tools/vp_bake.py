"""מחשב את הנתונים של המסך "תמצית סמנכ״לי חטיבות" (const VP_SUM) מקבצי Datwise.
שימוש: python3 tools/vp_bake.py <index.html> <hr.xlsx> <comp.xlsx> <events.xlsx> "DD/MM/YYYY"
        python3 tools/vp_bake.py --snapshot <comp.xlsx> "DD/MM/YYYY"      (תמונת מצב בלבד)
tools/dw_bake.py מריץ אותו לבד בסוף כל עדכון. בכל הרצה נשמרת ב-tools/vp_snapshots תמונת מצב
מסוכמת (חטיבה ונושא בלבד, בלי עובדים). ההשוואה היא מול תמונת המצב הקרובה ביותר ל-3 חודשים אחורה,
ורק על נושאים שנדרשו בשני המועדים."""
import json, os, re, sys, calendar
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
import openpyxl

ANNUAL = 'הדרכת בטיחות כלל מפעלית שנתי'
NEWEMP = 'הדרכת בטיחות לעובד חדש'
# עמודות טבלת המחלקות (A241), לפי הסדר של KIND_COLS ב-index.html
KIND = {'הדרכות': 0, 'לומדות': 1, 'בדיקות תעסוקתיות': 2, 'חתימות על מסמכים': 3, 'חתימות על סקרי סיכונים': 4, 'קרא וחתום': 5,
        'מינויים': 6, 'הסמכות': 6, 'רישיונות': 6}
KEEP_DAYS = 400


def rd(f):
    it = openpyxl.load_workbook(f).worksheets[0].iter_rows(values_only=True)
    H = [str(x or '').strip() for x in next(it)]
    return [dict(zip(H, ['' if x is None else str(x).strip() for x in r])) for r in it]


def D(s):
    try: return datetime.strptime(s[:10], '%d/%m/%Y').date()
    except ValueError: return None


def back(d, n):
    m = d.year * 12 + d.month - 1 - n
    y, m = m // 12, m % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def ok(r, ref):
    d, x = D(r['תאריך']), D(r['תאריך פקיעת תוקף'])
    return r['סטטוס משתתף'] not in ('לא קיימת', 'נכשל/ה') and bool(d) and (not x or x >= ref)


LOM_KEEP = re.compile(r'טופס [12](?!\d)')  # חד-פעמיים, לא מתאפסים
LOM_FROM = date(2027, 1, 1)  # A251: לומדה נחשבת הושלמה רק אם בוצעה מהתאריך הזה והלאה (כמו LOM_FROM ב-index.html)


def done(r, ref):
    return ok(r, ref) and (r['קטגוריה'] != 'לומדות' or bool(LOM_KEEP.search(r['נושא'])) or D(r['תאריך']) >= LOM_FROM)


def depts(Q, ref):
    """[מחלקה, עובדים, פוקעות ב-90 יום, [[בתוקף, נדרש] לכל עמודה]], מהמצב הנמוך לגבוה. שמות זהים עם ובלי "מחלקת" מאוחדים."""
    X = {}
    for r in Q:
        k = re.sub(r'^מחלקת\s*', '', r['מחלקה']); k = '' if k.startswith('ללא') else k
        x = X.setdefault(k, [set(), 0, [[0, 0] for _ in range(7)]]); o = done(r, ref); e = D(r['תאריך פקיעת תוקף'])
        c = x[2][KIND.get(r['קטגוריה'], 0)]; c[0] += o; c[1] += 1
        x[0].add(r['מספר עובד/ת'].lstrip('0')); x[1] += bool(o and e and (e - ref).days <= 90)
    tot = lambda x: [sum(c[i] for c in x[2]) for i in (0, 1)]
    return [[k, len(x[0]), x[1], x[2]] for k, x in sorted(X.items(), key=lambda t: (tot(t[1])[0] / tot(t[1])[1], -tot(t[1])[1], t[0]))]


def signed(Q):
    """על מה חותמים (A243): לכל אחת מעמודות החתימה, שמות המסמכים שנדרשים בחטיבה"""
    nm = lambda s: re.sub(r'^סקר סיכונים\s+', '', s.split(' - פיסיבי')[0]).strip()
    return [sorted({nm(r['נושא']) for r in Q if KIND.get(r['קטגוריה']) == c}) for c in (3, 4, 5)]


def active(q): return [r for r in q if r['סטטוס'] in ('פעיל/ה', 'פעיל')]


def snapshot(q, ref):
    subj, mon = defaultdict(lambda: defaultdict(lambda: [0, 0])), defaultdict(Counter)
    for r in q:
        c = subj[r['חטיבה']][r['קטגוריה'] + '|' + r['נושא']]; c[0] += (done if ref >= LOM_FROM else ok)(r, ref); c[1] += 1
        d = D(r['תאריך'])
        if d and back(ref, 14) < d <= ref: mon[r['חטיבה']][d.strftime('%Y-%m')] += 1
    return {'subj': subj, 'mon': mon}


def save_snap(q, ref, folder):
    os.makedirs(folder, exist_ok=True)
    json.dump(snapshot(q, ref), open(os.path.join(folder, ref.isoformat() + '.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    for f in os.listdir(folder):
        if f.endswith('.json') and date.fromisoformat(f[:-5]) < ref - timedelta(days=KEEP_DAYS): os.remove(os.path.join(folder, f))


def build(hr, comp, ev, ref, folder):
    q, h = active(rd(comp)), [r for r in rd(hr) if r['סטטוס'] in ('', 'פעיל/ה', 'פעיל')]
    ev = [r for r in rd(ev) if D(r['תאריך האירוע'])]
    save_snap(q, ref, folder)
    snaps = {date.fromisoformat(f[:-5]): json.load(open(os.path.join(folder, f), encoding='utf-8')) for f in os.listdir(folder) if f.endswith('.json')}
    frm, pfrm = back(ref, 3) + timedelta(days=1), back(ref, 6) + timedelta(days=1)
    older = [d for d in snaps if (ref - d).days >= 45 and d <= ref]
    base = min(older, key=lambda d: abs((d - back(ref, 3)).days)) if older else None
    keys = lambda s: {k for d in s['subj'].values() for k in d}
    now = snaps[ref]; common = keys(now) & keys(snaps[base]) if base else set()
    noLom = bool(base and base < LOM_FROM)  # תמונת הבסיס נספרה לפי הכלל הקודם, לכן לומדות לא נכנסות להשוואה
    if noLom: common = {k for k in common if not k.startswith('לומדות|')}
    m6, m12 = [[back(ref.replace(day=1), i).strftime('%Y-%m') for i in range(n - 1, -1, -1)] for n in (6, 12)]
    nid = lambda s: s.lstrip('0')
    sick = lambda L: sum(int(float(r['ימי מחלה'])) for r in L if re.fullmatch(r'\d+(\.\d+)?', r['ימי מחלה']))

    def one(v):
        f = lambda r: v is None or r['חטיבה'] == v
        Q = [r for r in q if f(r)]; gaps = [r for r in Q if not done(r, ref)]
        hires = {nid(r['מספר עובד/ת']) for r in h if f(r) and frm <= (D(r['תאריך תחילת עבודה']) or date.min) <= ref}
        ne = [r for r in Q if r['נושא'] == NEWEMP and nid(r['מספר עובד/ת']) in hires]
        exp = [r for r in Q if done(r, ref) and D(r['תאריך פקיעת תוקף']) and (D(r['תאריך פקיעת תוקף']) - ref).days <= 90]
        acc = [r for r in ev if f(r) and 'תאונת עבודה' in r['תת קטגוריית אירוע']]
        win = lambda a, b: [r for r in acc if a <= D(r['תאריך האירוע']) < b]
        A, B = win(frm, ref + timedelta(days=1)), win(pfrm, frm)

        def like(s):
            t = [0, 0]
            for d, S in s['subj'].items():
                if v is None or d == v:
                    for k, c in S.items():
                        if k in common: t[0] += c[0]; t[1] += c[1]
            return t
        # רשומות שחודשו או הוסרו נעלמות מהייצוא הנוכחי, ולכן לכל חודש נלקח המספר הגבוה מבין תמונות המצב
        mon = lambda m: max(sum(c.get(m, 0) for d, c in s['mon'].items() if v is None or d == v) for s in snaps.values())
        dept = Counter(r['מחלקה'] for r in Q)
        am = Counter(D(r['תאריך האירוע']).strftime('%Y-%m') for r in acc)
        return {'req': len(Q), 'ok': len(Q) - len(gaps), 'l0': like(snaps[base]) if base else [0, 0], 'l1': like(now),
                'acc': len(A), 'accP': len(B), 'sick': sick(A), 'sickP': sick(B),
                'ne': [sum(ok(r, ref) for r in ne), len(ne)], 'exp': len(exp), 'ann': sum(r['נושא'] == ANNUAL for r in exp),
                **({} if v is None else {'dep': depts(Q, ref), 'sig': signed(Q)}),
                'gapDept': [[k, n, dept[k]] for k, n in Counter(r['מחלקה'] for r in gaps if r['מחלקה']).most_common(5)],
                'mon': [mon(m) for m in m6], 'accm': [am[m] for m in m12]}

    cnt = Counter(r['חטיבה'] for r in q if r['חטיבה'] not in ('', 'ללא', 'הנהלה'))
    fmt = lambda d: d.strftime('%d/%m/%Y') if d else ''
    return {'asof': fmt(ref), 'from': fmt(frm), 'pfrom': fmt(pfrm), 'pto': fmt(frm - timedelta(days=1)), 'base': fmt(base), 'noLom': noLom,
            'm6': m6, 'm12': m12, 'all': one(None), 'div': [[d, one(d)] for d, _ in cnt.most_common()]}


if __name__ == '__main__':
    if sys.argv[1] == '--snapshot':
        save_snap(active(rd(sys.argv[2])), D(sys.argv[3]), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vp_snapshots')); sys.exit()
    P, HR, COMP, EV, DATE = sys.argv[1:6]
    V = build(HR, COMP, EV, D(DATE), os.path.join(os.path.dirname(os.path.abspath(P)), 'tools', 'vp_snapshots'))
    new = 'const VP_SUM = ' + json.dumps(V, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';'
    s = open(P, encoding='utf-8').read()
    s, n = re.subn(r'^const VP_SUM = .*;$', lambda m: new, s, count=1, flags=re.M)
    assert n == 1, 'VP_SUM לא נמצא'
    open(P, 'w', encoding='utf-8').write(s)
    print('vp', V['from'], V['asof'], 'base', V['base'], V['all']['ok'], V['all']['req'], 'acc', V['all']['acc'], V['all']['accP'])
